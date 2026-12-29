# -*- coding: utf-8 -*-
r"""P0S：合集卷（多套拼接/专题训练）答案回填
形态：一份文件里有多套「标题 + 题目段 + 答案段」，答案段标题与题目段标题同名。
做法：按标题切套 -> 题目段单独解析 -> 答案段自解析成 {题号:答案} -> 指纹匹配库题 -> 只回填答案
用法：
  python tools\series_repair.py --dry 30          抽查 30 卷，不写库
  python tools\series_repair.py --run 30          实写 30 卷（带备份）
  python tools\series_repair.py --rids 1,2 --apply  实写指定卷
"""
import os, sys, sqlite3, re, json, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

DB = os.path.join(ROOT, 'data', 'app.db')
TITLE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
PREF = re.compile(u'(专题[一二三四五六七八九十]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
ONE = re.compile(u'^(\\d{1,3})\\s*[.．、]\\s*([A-D])$')
JUNK = re.compile(u'见试题解答|见解析|略|解：|答：|无|\\-|—')


def fingerprint(s):
    s = re.sub(u'【IMG:[^】]*】', u'', s or u'')
    s = re.sub(u'[（(]\\s*[)）]', u'', s)
    s = re.sub(u'\\s+', u'', s)
    return s[:60]


def parse_ans_block(seg):
    ans, cur = {}, None
    for ln in seg:
        s = ln.strip()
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
            cur = int(m.group(1)); ans[cur] = m.group(2).strip()
        elif cur is not None:
            ans[cur] = (ans[cur] + u' ' + s).strip()
    return ans


def series_pairs(lines):
    """返回 [(题目段a,题目段b,答案段a,答案段b)]，不像合集卷返回 []"""
    out = _pairs_by_title(lines)
    if out:
        return out
    return _pairs_by_repeat(lines)


def _pairs_by_repeat(lines):
    """通用形态：任何 4~22 字的短行重复出现，就当分卷标题（模拟卷/第 N 套/第 X 部分）"""
    cand = {}
    for i, l in enumerate(lines):
        k = re.sub(u'\\s+', u'', l or u'')
        if not (4 <= len(k) <= 22):
            continue
        if parser.OPT_LINE.match(l) or parser.NUM_LINE.match(l):
            continue
        if u'答案' in k or u'解析' in k:
            continue
        cand.setdefault(k, []).append(i)
    heads = sorted([(v[0], k) for k, v in cand.items() if 2 <= len(v) <= 8], key=lambda x: x[0])
    if len(heads) < 6:
        return []
    n = len(heads)
    split = next((j for j in range(1, n) if heads[j][1] == heads[0][1]), None)
    if not split or split < 3 or n - split < 3:
        return []
    a_keys = [heads[i][1] for i in range(split)]
    b_keys = [heads[j][1] for j in range(split, min(2 * split, n))]
    hit = len(set(a_keys) & set(b_keys)) / max(len(set(a_keys)), 1)
    if hit < 0.6:
        return []
    qmap, amap = {}, {}
    for i in range(split):
        qmap.setdefault(heads[i][1], []).append(heads[i][0])
    for j in range(split, n):
        amap.setdefault(heads[j][1], []).append(heads[j][0])
    qpos = [heads[i][0] for i in range(split)]
    out = []
    for k, qa in qmap.items():
        if k not in amap:
            continue
        a0 = qa[0]
        a1 = min([x for x in qpos if x > a0] + [heads[split][0]])
        b0 = amap[k][0]
        b1 = min([x for x in [heads[j][0] for j in range(split, n)] if x > b0] + [len(lines)])
        if a1 - a0 >= 8 and b1 - b0 >= 1:
            out.append((a0, a1, b0, b1))
    out.sort()
    return out


def _pairs_by_title(lines):
    ts = [(i, re.sub(u'\\s+', u'', l)) for i, l in enumerate(lines) if TITLE.match(l)]
    if len(ts) < 6:
        return []
    pres = [PREF.match(k).group(1) if PREF.match(k) else k for _, k in ts]
    if pres[0] not in pres[1:]:
        return []
    split = next(j for j, p in enumerate(pres) if j > 0 and p == pres[0])
    if split < 3 or len(ts) - split < 3:
        return []
    qset, aset, out = {}, {}, []
    for i in range(split):
        qset.setdefault(pres[i], []).append(ts[i][0])
    for j in range(split, len(ts)):
        aset.setdefault(pres[j], []).append(ts[j][0])
    qb_all = [ts[x][0] for x in range(split)]
    for p, qa in qset.items():
        if p not in aset:
            continue
        a0 = qa[0]
        a1 = min([x for x in qb_all if x > a0] + [ts[split][0]])
        b0 = aset[p][0]
        b1 = min([ts[j][0] for j in range(split, len(ts)) if ts[j][0] > b0] + [len(lines)])
        if a1 - a0 >= 8 and b1 - b0 >= 1:
            out.append((a0, a1, b0, b1))
    return out


def repair_one(rid, conn, apply=False, bak=None):
    r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    except Exception as e:
        return {'rid': rid, 'err': u'提取失败 %s' % e}
    pairs = series_pairs(lines)
    if not pairs:
        return {'rid': rid, 'err': u'非合集形态'}
    subj = r['subject'] or ''
    got = []
    for (qa, qb, aa, ab) in pairs:
        qs = parser.parse_lines(lines[qa:qb], subject=subj, keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        ans = parse_ans_block(lines[aa:ab])
        for q in qs:
            a = (ans.get(q.get('seq')) or u'').strip()
            if not a or JUNK.search(a) and len(a) <= 6:
                continue
            fp = fingerprint(q.get('stem'))
            if len(fp) >= 12:
                got.append((fp, a))
    if not got:
        return {'rid': rid, 'err': u'未解析出答案'}
    # 指纹 -> 库题（同卷内唯一）
    rows = conn.execute('SELECT id,stem,answer,has_answer FROM questions WHERE resource_id=?', (rid,)).fetchall()
    index = {}
    for row in rows:
        fp = fingerprint(row['stem'])
        index.setdefault(fp, []).append(row)
    fill = conflict = 0
    todo = []
    for fp, a in got:
        cand = index.get(fp) or []
        if len(cand) != 1:
            continue
        row = cand[0]
        old = (row['answer'] or u'').strip()
        if old:
            if old != a and not JUNK.search(old):
                conflict += 1
            continue
        todo.append((row['id'], a))
    fill = len(todo)
    if apply and todo:
        cur = conn.cursor()
        for qid, a in todo:
            old = cur.execute('SELECT answer,has_answer FROM questions WHERE id=?', (qid,)).fetchone()
            if bak:
                cur.execute('INSERT OR REPLACE INTO %s(qid,old_answer,new_answer,rid,at) VALUES(?,?,?,?,?)' % bak,
                            (qid, old['answer'] or u'', a, rid, datetime.datetime.now().isoformat(timespec='seconds')))
            cur.execute('UPDATE questions SET answer=?,has_answer=1 WHERE id=?', (a, qid))
            cur.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                        (qid, rid, 'P0S', 'fill_ans', a[:60], 2, datetime.datetime.now().isoformat(timespec='seconds')))
        conn.commit()
    return {'rid': rid, 'series': len(pairs), 'parsed': len(got), 'fill': fill, 'conflict': conflict}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', type=int, default=0)
    ap.add_argument('--run', type=int, default=0)
    ap.add_argument('--rids', default='')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--named', action='store_true')
    args = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=90)
    conn.row_factory = sqlite3.Row
    if args.named:
        rids = [x[0] for x in conn.execute(
            "SELECT r.id FROM resources r JOIN questions q ON q.resource_id=r.id "
            "WHERE q.has_answer=0 AND q.pickable=1 AND r.name LIKE '%答案%' GROUP BY r.id").fetchall()]
    elif args.rids:
        rids = [int(x) for x in args.rids.split(',')]
    else:
        n = args.run or args.dry or 10
        rids = [x[0] for x in conn.execute(
            'SELECT resource_id,count(*) c FROM questions WHERE has_answer=0 AND pickable=1 '
            'GROUP BY resource_id ORDER BY c DESC LIMIT ?', (n,)).fetchall()]
    bak = None
    if args.run or args.apply:
        bak = '_p0s_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, old_answer TEXT, new_answer TEXT, rid INTEGER, at TEXT)' % bak)
        conn.commit()
    tot = {'fill': 0, 'conflict': 0, 'skip': 0}
    for rid in rids:
        res = repair_one(rid, conn, apply=bool(args.run or args.apply), bak=bak)
        if 'err' in res:
            tot['skip'] += 1
            print(u'  rid=%-6d SKIP %s' % (rid, res['err']))
        else:
            tot['fill'] += res['fill']; tot['conflict'] += res['conflict']
            print(u'  rid=%-6d 套%-2d 解析题%-4d 可回填%-4d 冲突%d' % (
                rid, res['series'], res['parsed'], res['fill'], res['conflict']))
    print(u'\n合计 可回填 %d / 冲突 %d / 跳过卷 %d' % (tot['fill'], tot['conflict'], tot['skip']))
    if args.run:
        print(u'备份表 %s' % bak)


if __name__ == '__main__':
    main()
