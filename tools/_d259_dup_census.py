# -*- coding: utf-8 -*-
"""D259 分诊（换判据）：不依赖 PDF 题号格式，用库内重复题干率判「重号错位卷」"""
import sqlite3, sys, json, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

t0 = time.time()
rows = list(con.execute("""
SELECT resource_id rid, COUNT(*) n, COUNT(DISTINCT trim(coalesce(stem,''))) d
FROM questions GROUP BY resource_id HAVING n >= 50
"""))
print('参与分诊的卷（题数>=50）: %d，耗时 %.0fs' % (len(rows), time.time() - t0))

recs = []
for r in rows:
    n, d = r['n'], r['d']
    dup_rate = (n - d) * 1.0 / n
    recs.append((r['rid'], n, d, n - d, dup_rate))

import csv
OUT = r'E:\jin\netclass\data\export\D259_重号错位_全库.csv'
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'n_q', 'n_uniq', 'dup_pairs', 'dup_rate'])
    w.writerows(recs)

buckets = [(0, 0.02), (0.02, 0.05), (0.05, 0.10), (0.10, 0.20), (0.20, 9)]
print('\n重复题干率分布（共 %d 卷）：' % len(recs))
for lo, hi in buckets:
    c = sum(1 for x in recs if lo <= x[4] < hi)
    print('  %5.0f%% - %5.0f%%: %6d 卷 (%.1f%%)' % (lo * 100, hi * 100, c, c * 100.0 / len(recs)))

hi = sorted([x for x in recs if x[4] >= 0.05], key=lambda x: -x[4])
print('\n重复率 >=5%% 的卷: %d（占 %.1f%%）' % (len(hi), len(hi) * 100.0 / len(recs)))
print('  其中 >=10%%: %d 卷' % sum(1 for x in hi if x[4] >= 0.10))
for x in hi[:12]:
    print('   rid %-7s 题%4d 唯一%4d 重复%3d  %.0f%%' % (x[0], x[1], x[2], x[3], x[4] * 100))
print('CSV ->', OUT)
