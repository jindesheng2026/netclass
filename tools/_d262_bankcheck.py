# -*- coding: utf-8 -*-
"""D262 第二步：库里现有题 vs 原卷对照（逐一覆盖率），对不上的标 unverified
python _d262_bankcheck.py            # 只报
python _d262_bankcheck.py --apply    # 标 flag + pickable=0
"""
import sys, os, sqlite3, json, time, csv
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import origcheck as OC

RIDS = [732806, 732808, 732809, 732816, 732817, 732819, 732825, 732829, 732830, 732831]
APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row

tot = badtot = 0
rows = []
bak = []
for rid in RIDS:
    r = con.execute('SELECT path,name,subject FROM resources WHERE id=?', (rid,)).fetchone()
    if not r or not os.path.exists(r['path'] or ''):
        print('%s 无源文件' % rid); continue
    qs = [dict(x) for x in con.execute(
        'SELECT id,seq,stem,answer,pickable FROM questions WHERE resource_id=? ORDER BY seq,id', (rid,))]
    if not qs:
        print('%s 无题' % rid); continue
    pairs, verdict = OC.check_file(r['path'], qs, subsup=False)
    cov = {p[0]: (p[1], p[2]) for p in pairs}
    idmap = {}
    for q in qs:
        idmap.setdefault(q['seq'], q)
    bad = [idmap[s] for s, _n, c in pairs if c < OC.MINCOV and s in idmap]
    tot += len(qs); badtot += len(bad)
    print('卷%-6d %-34s verdict=%-8s 题%-3d 对不上%-3d' % (rid, (r['name'] or '')[:32], verdict, len(qs), len(bad)))
    for q in bad:
        n, c = cov.get(q['seq'], (None, 0.0))
        rows.append([rid, q['id'], q['seq'], n, '%.2f' % c, q['pickable'], (q['stem'] or '')[:56]])
        bak.append({'id': q['id'], 'pickable': q['pickable']})

print('\n合计 %d 题，对不上 %d 题（%.1f%%）' % (tot, badtot, 100.0 * badtot / max(1, tot)))
ts = time.strftime('%Y%m%d_%H%M%S')
p = r'E:\jin\netclass\data\export\D262_库内失配_%s.csv' % ts
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', '卷面题号', '覆盖率', '原pickable', '题干前56字'])
    for x in rows:
        w.writerow(x)
print(p)

if APPLY and rows:
    bp = r'E:\jin\netclass\data\backup\D262_库内unverified_%s.json' % ts
    json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False)
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    for x in rows:
        rid, qid, seq, n, c = x[0], x[1], x[2], x[3], x[4]
        con.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                    "VALUES(?,?,?,?,?,?,?,1)", (qid, rid, 'orig_unverified', 2,
                                                 '原卷对照覆盖率 %s（卷面题号 %s）' % (c, n), now, 'd262'))
        con.execute('UPDATE questions SET pickable=0 WHERE id=?', (qid,))
    con.commit()
    print('已标 orig_unverified + pickable=0：%d 条；备份 %s' % (len(rows), bp))
    print('池内题数 %d' % con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
