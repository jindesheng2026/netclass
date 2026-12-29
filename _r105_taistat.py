# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')))
print('总台账',len(rows))
by=collections.Counter((r['年级'],r['桶码']) for r in rows)
for k,n in sorted(by.items()): print(k,n)
print('\n桶码合计',collections.Counter(r['桶码'] for r in rows))
