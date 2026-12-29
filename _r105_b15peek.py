# -*- coding: utf-8 -*-
import csv, os, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
fp=os.path.join(EXP,'_r105_B15子类拆分_20261216.csv')
rows=list(csv.DictReader(open(fp,encoding='utf-8-sig')))
print('列:',list(rows[0].keys()))
print('行数',len(rows))
c=collections.Counter(r.get('子类','') for r in rows)
print(c)
for r in rows[:5]:
    print(r)
