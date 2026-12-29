# -*- coding: utf-8 -*-
u"""
P0A：单套卷「答案段在文本里、但库内没抽到」-> 按题号直接回填
判据：找答案区（参考答案标题 / 紧凑答案块 1．B 2.A…），解析成 {题号:答案}，
     要求题号最大值与库内题数相当（差<=8），再按 seq 回填 has_answer=0 的题。
用法：
  python tools\ans_direct.py --dry 50
  python tools\ans_direct.py --apply 50
"""
import os, sys, sqlite3, re, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

DB = os.path.join(ROOT, 'data', 'app.db')
HEAD = re.compile(u'^\\s*(?:参考答案|答案与解析|答案及?解析|【答案】|答案解析|答案部分)\\s*[:：]?')
KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
ONE = re.compile(u'^(\\d{1,3})\\s*[.．、]\\s*([A-D])$')
JUNK = re.compile(u'见试题解答|见解析|略|解：|答：|无')


def find_zone(lines):
    """返回答案区起点；None 表示找不到"""
    n = len(lines)
    # 1) 参考答案标题
    for i, l in enumerate(lines):
        if i > n * 0.12 and HEAD.match(l):
            return i
    # 2) 紧凑答案块：一行 >=3 组「N．字母」且从 1 起连续
    best = None
    for i, l in enumerate(lines):
        ms = KEY.findall(l)
        if len(ms) < 3:
            continue
        nums = [int(a) for a, _ in ms]
        if nums[0] != 1:
            continue
        if sum(1 for a, b in zip(nums, nums[1:]) if b == a + 1) < len(nums) - 2:
            continue
        if i > n * 0.3:
            best = i
            break
    return best


def parse_zone(seg):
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


def handle(rid, conn, apply=False, bak=None):
    r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    except Exception as e:
        return {'rid': rid, 'err': u'提取失败'}
    lines = [parser.SUBQ_NORM.sub(r'【\1】', x) if x else x for x in lines]
    z = find_zone(lines)
    if z is None:
        return {'rid': rid, 'err': u'无答案区'}
    amap = parse_zone(lines[z:])
    # 只保留有实质内容的
    amap = {k: v for k, v in amap.items() if v and not (JUNK.search(v) and len(v) <= 6)}
    if len(amap) < 10:
        return {'rid': rid, 'err': u'答案区太薄(%d)' % len(amap)}
    rows = conn.execute('SELECT id,seq,answer FROM questions WHERE resource_id=?', (rid,)).fetchall()
    if not rows:
        return {'rid': rid, 'err': u'库内无题'}
    maxseq = max([x['seq'] or 0 for x in rows] or [0])
    if abs(maxseq - max(amap)) > 8:
        return {'rid': rid, 'err': u'题号对不上 库%d 答案%d' % (maxseq, max(amap))}
    hit = sum(1 for x in rows if (amap.get(x['seq']) or u'').strip())
    todo = [(x['id'], amap[x['seq']]) for x in rows
            if x['seq'] in amap and not (x['answer'] or u'').strip()]
    if apply and todo:
        cur = conn.cursor()
        for qid, a in todo:
            if bak:
                cur.execute('INSERT OR REPLACE INTO %s(qid,old_answer,new_answer,rid,at) VALUES(?,?,?,?,?)' % bak,
                            (qid, u'', a, rid, datetime.datetime.now().isoformat(timespec='seconds')))
            cur.execute('UPDATE questions SET answer=?,has_answer=1 WHERE id=?', (a, qid))
            cur.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                        (qid, rid, 'P0A', 'fill_ans', a[:60], 2, datetime.datetime.now().isoformat(timespec='seconds')))
        conn.commit()
    return {'rid': rid, 'zone': z, 'ans': len(amap), 'hit': hit, 'fill': len(todo),
            'cover': hit / max(len(rows), 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', type=int, default=0)
    ap.add_argument('--apply', type=int, default=0)
    args = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=90); conn.row_factory = sqlite3.Row
    n = args.apply or args.dry or 20
    rids = [x[0] for x in conn.execute(
        'SELECT resource_id,count(*) c FROM questions WHERE has_answer=0 AND pickable=1 '
        'GROUP BY resource_id HAVING c>=10 ORDER BY c DESC LIMIT ?', (n,)).fetchall()]
    bak = None
    if args.apply:
        bak = '_p0a_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, old_answer TEXT, new_answer TEXT, rid INTEGER, at TEXT)' % bak)
        conn.commit()
    tf = 0; ok = 0
    for rid in rids:
        res = handle(rid, conn, bool(args.apply), bak)
        if 'err' in res:
            print(u'  rid=%-7d SKIP %s' % (rid, res['err']))
        else:
            ok += 1; tf += res['fill']
            print(u'  rid=%-7d 答案区@%-5d 答案项%-3d 覆盖%.0f%% 可填%d' % (
                rid, res['zone'], res['ans'], res['cover'] * 100, res['fill']))
    print(u'\n命中卷 %d / %d，可回填 %d' % (ok, len(rids), tf))


if __name__ == '__main__':
    main()
