# -*- coding: utf-8 -*-
"""对跨页串图候选再筛：只留「该图页号小于本题其它图页号」的（真跨页迹象）"""
import csv, re, os
SRC = r"E:\jin\netclass\data\export\跨页串图清单_20261212.csv"
OUT = r"E:\jin\netclass\data\export\跨页串图_严格_20261212.csv"
NAME = re.compile(u'p\\d+_x(\\d+)_[\\d_]+')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
keep, stat = [], {1: 0, 2: 0}
for r in rows:
    m = NAME.search(r['串进来的图'])
    if not m:
        continue
    fpg = int(m.group(1))
    others = [int(x.group(1)) for x in NAME.finditer(r['images'] or u'') if x.group(0) != r['串进来的图']]
    pseq = r['上题seq']
    stat[1 if pseq and int(pseq) == int(r['seq']) - 1 else 2] += 1
    if others and fpg < min(others):
        keep.append(r)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(keep)
print('候选 %d（与上一题 %d / 与上上题 %d）→ 严格 %d' % (len(rows), stat[1], stat[2], len(keep)))
print('->', OUT)
