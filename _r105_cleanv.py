# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_clean复核_20261216.csv'),encoding='utf-8-sig')))
for v in ['可写','hold残留','新文残留','IMG断头','缺结论']:
    rs=[r for r in rows if r['判定']==v]
    print('\n===',v,' 共',len(rs))
    for r in rs[:6]:
        print(f" #{r['题目id']} {r['桶码']} 旧={r['旧值前80']}")
        if r['新值前80']: print(f"      新={r['新值前80']}")
