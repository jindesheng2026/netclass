# -*- coding: utf-8 -*-
"""D259 细化：把「题干重复」拆成「相邻重复（切题切坏）」与「隔行重复（题本身重复）」"""
import sqlite3, sys, csv
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

rids = []
with open(r'E:\jin\netclass\data\export\D259_重号错位_全库.csv', encoding='utf-8-sig') as f:
    for x in csv.DictReader(f):
        if float(x['dup_rate']) >= 0.05:
            rids.append((int(x['rid']), int(x['n_q']), float(x['dup_rate'])))

rows = []
for rid, n, rate in rids:
    qs = [(q['seq'], (q['stem'] or '').strip()) for q in
          con.execute('SELECT seq, stem FROM questions WHERE resource_id=? ORDER BY seq', (rid,))]
    adj = far = 0
    prev = None
    for _, s in qs:
        if prev is not None and s == prev:
            adj += 1
        prev = s
    # 隔行重复：出现过但不相邻的
    seen = {}
    for _, s in qs:
        seen[s] = seen.get(s, 0) + 1
    far = sum(c - 1 for c in seen.values() if c > 1) - adj
    rows.append((rid, n, round(rate, 4), adj, round(adj * 1.0 / n, 4), far))

OUT = r'E:\jin\netclass\data\export\D259_相邻重复_701卷.csv'
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'n_q', 'dup_rate', 'adj_dup', 'adj_rate', 'far_dup'])
    w.writerows(rows)

print('701 卷中：')
print('  相邻重复率 >=20%%: %d 卷' % sum(1 for r in rows if r[4] >= 0.20))
print('  相邻重复率 10-20%%: %d 卷' % sum(1 for r in rows if 0.10 <= r[4] < 0.20))
print('  相邻重复率 5-10%% : %d 卷' % sum(1 for r in rows if 0.05 <= r[4] < 0.10))
print('  相邻重复率 <5%%（多为题本身重复）: %d 卷' % sum(1 for r in rows if r[4] < 0.05))
tot = sum(r[1] for r in rows)
adj_tot = sum(r[3] for r in rows)
print('\n这 701 卷共 %d 题，其中相邻重复 %d 条（%.1f%%）' % (tot, adj_tot, adj_tot * 100.0 / tot))
print('CSV ->', OUT)
print('\n样例（相邻重复率最高 8 卷）:')
for r in sorted(rows, key=lambda x: -x[4])[:8]:
    nm = con.execute('SELECT name FROM resources WHERE id=?', (r[0],)).fetchone()
    print('  rid %-7s 题%4d 相邻重复%3d(%.0f%%) 隔行%3d  %s' % (
        r[0], r[1], r[3], r[4] * 100, r[5], nm['name'][:34]))
