# -*- coding: utf-8 -*-
"""统计全学科在池 clean/source 候选分桶分布，定位可自动修子集。不改库。"""
import csv, collections, os
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_全学科在池病害清单_20261216.csv'),encoding='utf-8-sig')))
by=collections.defaultdict(collections.Counter)
for r in rows:
    by[r['学科']][r['桶码'].split('_')[0]]+=1
for s,c in sorted(by.items(),key=lambda x:-sum(x[1].values())):
    print(s, dict(c.most_common()), '合计', sum(c.values()))
print('总在池行',len(rows))
