# -*- coding: utf-8 -*-
import csv, os, datetime
EXP=r'E:\jin\netclass\data\export'; TODAY='20261216'
fs=['_r105_跨年级回源主清单_v2_20261216.csv','_r105_B21回填候选_20261216.csv','_r105_B21复核_20261216.csv',
 '_r105_B14复核_20261216.csv','_r105_B01复核_20261216.csv','_r105_B16复核_20261216.csv',
 '_r105_clean复核_20261216.csv','_r105_B06全库分级_20261216.csv','_r105_B15全库分级_20261216.csv']
for f in fs:
    p=os.path.join(EXP,f)
    if os.path.exists(p):
        n=sum(1 for _ in csv.DictReader(open(p,encoding='utf-8-sig')))
        print(f'{n:6d}  {f}')
    else: print('缺失',f)
