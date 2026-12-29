# -*- coding: utf-8 -*-
"""输出疑似整卷错位卷名单（相邻重复率 >=10%）"""
import sqlite3, sys, csv
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
SRC = r'E:\jin\netclass\data\export\D259_相邻重复_701卷.csv'
DST = r'E:\jin\netclass\data\export\D259_疑似整卷错位卷.csv'

rows = []
with open(SRC, encoding='utf-8-sig') as f:
    for x in csv.DictReader(f):
        if float(x['adj_rate']) >= 0.10:
            rows.append((int(x['rid']), int(x['n_q']), int(x['adj_dup']),
                         float(x['adj_rate']), float(x['dup_rate'])))

out = []
for rid, n, adj, ar, dr in sorted(rows, key=lambda r: -r[3]):
    r = con.execute('SELECT name, subject, category FROM resources WHERE id=?', (rid,)).fetchone()
    out.append(dict(rid=rid, name=(r['name'] or '')[:46], subject=r['subject'],
                    category=r['category'], n_q=n, adj_dup=adj,
                    adj_rate=round(ar * 100, 1), dup_rate=round(dr * 100, 1)))

with open(DST, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)

print('疑似整卷错位 %d 卷，共 %d 题（相邻重复 %d 条）' % (
    len(out), sum(x['n_q'] for x in out), sum(x['adj_dup'] for x in out)))
print('按学科:', end=' ')
from collections import Counter
print(Counter(x['subject'] for x in out).most_common())
print('\n前 10:')
for x in out[:10]:
    print('  %-7s 题%4d 相邻%3d(%4.1f%%) %-10s %s' % (
        x['rid'], x['n_q'], x['adj_dup'], x['adj_rate'], x['subject'], x['name']))
print('\nCSV ->', DST)
