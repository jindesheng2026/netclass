# -*- coding: utf-8 -*-
r"""
P0B：试卷卷 <-> 同目录答案卷，按「章节小标题」逐段配对回填
形态：试卷（第X讲 / 往届真题·中考导向 / 备考训练·夯实提分）+ 同书答案册，标题一一对应
用法：
  python tools\pair_ans.py --paper 20160 --key 20159           试算
  python tools\pair_ans.py --paper 20160 --key 20159 --apply   写库
"""
import os, sys, sqlite3, re, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

DB = os.path.join(ROOT, 'data', 'app.db')
SEC = re.compile(u'^\\s*(第[一二三四五六七八九十]+部分|第[一二三四五六七八九十]+章|第[一二三四五六七八九十]+讲|第[一二三四五六七八九十]+节|'
                 u'往届真题[·\u3000]*中考导向|备考训练[·\u3000]*夯实提分|专题[一二三四五六七八九十]+)')
KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
ONE = re.compile(u'^(\\d{1,3})\\s*[.．、]\\s*([A-D])$')
JUNK = re.compile(u'见试题解答|见解析|略|解：|答：|无')


def fingerprint(s):
    s = re.sub(u'【IMG:[^】]*】', u'', s or u'')
    s = re.sub(u'[（(]\\s*[)）]', u'', s)
    s = re.sub(u'\\s+', u'', s)
    return s[:60]


MAJOR = re.compile(u'^\\s*(第[一二三四五六七八九十]+部分|第[一二三四五六七八九十]+章|第[一二三四五六七八九十]+讲|第[一二三四五六七八九十]+节|专题[一二三四五六七八九十]+)')
MINOR = re.compile(u'^\\s*(往届真题[·\u3000]*中考导向|备考训练[·\u3000]*夯实提分|模拟[·\u3000]*冲刺|真题[·\u3000]*体验)')


def _squash(s):
    return re.sub(u'\\s+', u'', s or u'')


def segs(lines):
    idx = [(i, _squash(l)) for i, l in enumerate(lines) if MAJOR.match(l)]
    out = []
    for k, (i, t) in enumerate(idx):
        e = idx[k + 1][0] if k + 1 < len(idx) else len(lines)
        if e - i >= 6:
            out.append((t, i, e))
    return out


def ans_map(seg):
    ans, cur = {}, None
    for ln in seg:
        s = (ln or u'').strip()
        if not s:
            continue
        m1 = ONE.match(s)
        if m1:
            ans[int(m1.group(1))] = m1.group(2); cur = None; continue
        ms = KEY.findall(s)
        if len(ms) >= 2:
            for a, b in ms:
                ans[int(a)] = b
            cur = None; continue
        m = parser.NUM_LINE.match(s)
        if m:
            cur = int(m.group(1))
            rest = m.group(2).strip()
            mm = re.match(u'([A-D])[\\s\\u3000]*(?:解析|分析|详解|点评|答案)\\s*[：:，,]*', rest)
            if mm and len(rest) > 1:
                ans[cur] = mm.group(1); cur = None
            else:
                ans[cur] = rest
        elif cur is not None:
            ans[cur] = (ans[cur] + u' ' + s).strip()
    return ans


def ans_map_multi(seg):
    u"""答案段内可能分「往届真题 / 备考训练」两批，题号各自从头起——按批合并、题号接续"""
    idx = [i for i, l in enumerate(seg) if MINOR.match(l)]
    if not idx:
        return ans_map(seg)
    out, off = {}, 0
    for k, a in enumerate(idx):
        b = idx[k + 1] if k + 1 < len(idx) else len(seg)
        am = ans_map(seg[a:b])
        if not am:
            continue
        pre = ans_map(seg[idx[k - 1] if k else 0:a]) if k == 0 and a > 0 else {}
        if k == 0 and pre:
            for n, v in pre.items():
                out[n] = v
            off = max(pre)
        mx = max(am)
        for n, v in am.items():
            out[off + n] = v
        off += mx
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--paper', type=int, required=True)
    ap.add_argument('--key', type=int, required=True)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=90); conn.row_factory = sqlite3.Row
    rows = {}
    for rid in (args.paper, args.key):
        r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
        media = os.path.join(ROOT, 'data', 'media', str(rid))
        os.makedirs(media, exist_ok=True)
        lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
        rows[rid] = (r, lines)
    rp, lp = rows[args.paper]; rk, lk = rows[args.key]
    sp, sk = segs(lp), segs(lk)
    print(u'试卷段 %d，答案段 %d' % (len(sp), len(sk)))
    print(u'--- 试卷段标题 ---')
    for t, a, b in sp[:30]:
        print(u'   [%5d-%5d] %s' % (a, b, t[:40]))
    print(u'--- 答案段标题 ---')
    for t, a, b in sk[:30]:
        print(u'   [%5d-%5d] %s' % (a, b, t[:40]))
    cnt = {}
    ka = {}
    for t, a, b in sk:
        n = cnt.get(t, 0); cnt[t] = n + 1
        ka[(t, n)] = (a, b)
    cnt2 = {}
    todo, nmatch, nseg = [], 0, 0
    for t, a, b in sp:
        n = cnt2.get(t, 0); cnt2[t] = n + 1
        if (t, n) not in ka:
            continue
        aa, ab = ka[(t, n)]
        qs = parser.parse_lines(lp[a:b], subject=(rp['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        am = {k: v for k, v in ans_map_multi(lk[aa:ab]).items()
              if v and not (JUNK.search(v) and len(v) <= 6)}
        if not am:
            continue
        nseg += 1
        for q in qs:
            v = (am.get(q.get('seq')) or u'').strip()
            if not v:
                continue
            fp = fingerprint(q.get('stem'))
            if len(fp) >= 12:
                todo.append((fp, v, q.get('stem')))
    print(u'配对段 %d，解析出答案项 %d' % (nseg, len(todo)))
    qrows = conn.execute('SELECT id,stem,answer FROM questions WHERE resource_id=?', (args.paper,)).fetchall()
    idx = {}
    for x in qrows:
        idx.setdefault(fingerprint(x['stem']), []).append(x)
    fill, conflict, miss = [], 0, 0
    for fp, v, st in todo:
        c = idx.get(fp) or []
        if len(c) != 1:
            miss += 1; continue
        old = (c[0]['answer'] or u'').strip()
        if old:
            if old != v and not JUNK.search(old):
                conflict += 1
            continue
        fill.append((c[0]['id'], v))
    print(u'指纹唯一命中 %d，可回填 %d，冲突 %d' % (len(todo) - miss, len(fill), conflict))
    if args.apply and fill:
        bak = '_p0b_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, old_answer TEXT, new_answer TEXT, rid INTEGER, at TEXT)' % bak)
        cur = conn.cursor()
        for qid, v in fill:
            cur.execute('INSERT OR REPLACE INTO %s(qid,old_answer,new_answer,rid,at) VALUES(?,?,?,?,?)' % bak,
                        (qid, u'', v, args.paper, datetime.datetime.now().isoformat(timespec='seconds')))
            cur.execute('UPDATE questions SET answer=?,has_answer=1 WHERE id=?', (v, qid))
            cur.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                        (qid, args.paper, 'P0B', 'fill_ans', v[:60], 2, datetime.datetime.now().isoformat(timespec='seconds')))
        conn.commit()
        print(u'已写库 %d 条，备份 %s' % (len(fill), bak))
        for qid, v in fill[:6]:
            print(u'   #%s -> %r' % (qid, v[:30]))


if __name__ == '__main__':
    main()
