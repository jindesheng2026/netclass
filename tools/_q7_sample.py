# -*- coding: utf-8 -*-
"""抽样 18 卷（8 docx / 6 pdf / 4 doc）做解析试跑"""
import csv, random, os
ROOT = r'E:\jin\netclass'
src = os.path.join(ROOT, 'data', 'Q7清单_20261210.csv')
rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))
random.seed(7)
pick = []
for ext, n in (('.docx', 8), ('.pdf', 6), ('.doc', 4)):
    cand = [r for r in rows if r['ext'] == ext]
    pick += random.sample(cand, min(n, len(cand)))
out = os.path.join(ROOT, 'data', 'Q7抽样18_20261210.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['id', 'name', 'path', 'ext', 'size'])
    w.writeheader(); w.writerows(pick)
print('抽样 %d 卷 -> %s' % (len(pick), out))
for p in pick:
    print('  %s %s' % (p['ext'], p['name'][:60]))
