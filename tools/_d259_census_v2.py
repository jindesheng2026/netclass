# -*- coding: utf-8 -*-
"""D259 v2：排除占位题干后，重算全库「相邻重复率」"""
import sqlite3, sys, csv
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
PLACE = '（题干缺失，仅存答案与解析）'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

rows = list(con.execute("""
SELECT resource_id rid, COUNT(*) n FROM questions GROUP BY resource_id HAVING n>=50
"""))
print('卷（题数>=50）: %d' % len(rows))

recs = []
for r in rows:
    qs = [(q['stem'] or '').strip() for q in
          con.execute('SELECT stem FROM questions WHERE resource_id=? ORDER BY seq', (r['rid'],))]
    real = [s for s in qs if s and s != PLACE]
    adj = 0
    prev = None
    for s in real:
        if prev is not None and s == prev:
            adj += 1
        prev = s
    rate = adj / max(1, len(real))
    recs.append((r['rid'], len(qs), len(real), adj, rate))

OUT = r'E:\jin\netclass\data\export\D259v2_相邻重复_全库.csv'
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'n_q', 'n_real', 'adj_dup', 'adj_rate'])
    w.writerows(recs)

for lo in (0.30, 0.20, 0.10, 0.05):
    c = sum(1 for x in recs if x[4] >= lo)
    print('  相邻重复率 >=%2.0f%%: %4d 卷 (%.1f%%)  题数 %d' % (
        lo * 100, c, c * 100.0 / len(recs), sum(x[1] for x in recs if x[4] >= lo)))
print('\n>=10% 前 10 卷:')
for x in sorted([y for y in recs if y[4] >= 0.10], key=lambda y: -y[4])[:10]:
    nm = con.execute('SELECT name FROM resources WHERE id=?', (x[0],)).fetchone()
    print('  %-7s 题%4d 有效%4d 相邻%3d(%.0f%%) %s' % (x[0], x[1], x[2], x[3], x[4] * 100, nm['name'][:36]))
print('CSV ->', OUT)
