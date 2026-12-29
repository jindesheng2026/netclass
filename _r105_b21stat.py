# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B21复核_20261216.csv'),encoding='utf-8-sig')))
print('总行',len(rows))
print('在池列取值',collections.Counter(r['在池'] for r in rows))
pool=[r for r in rows if r['在池']=='是']
print('在池',len(pool),collections.Counter((r['年级'],r['判定']) for r in pool))
