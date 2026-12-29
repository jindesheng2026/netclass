# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
for f in ['_r105_B14复核_20261216.csv','_r105_B01复核_20261216.csv','_r105_B16复核_20261216.csv','_r105_B21复核_20261216.csv','_r105_clean复核_20261216.csv','_r105_B21回填候选_20261216.csv']:
    p=os.path.join(EXP,f)
    if os.path.exists(p):
        r=next(csv.reader(open(p,encoding='utf-8-sig')))
        print(f,'=>',r)
