# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
for f in ['_r105_B14复核_20261216.csv','_r105_B01复核_20261216.csv','_r105_B16复核_20261216.csv','_r105_B21复核_20261216.csv']:
    rows=list(csv.DictReader(open(os.path.join(EXP,f),encoding='utf-8-sig')))
    print(f,'在池=',collections.Counter(r.get('在池') for r in rows),'判定=',collections.Counter(r.get('判定') for r in rows))
