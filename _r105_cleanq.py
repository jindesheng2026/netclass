# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
rows={r['题目id']:r for r in csv.DictReader(open(os.path.join(EXP,'_r105_clean复核_20261216.csv'),encoding='utf-8-sig'))}
for q in ['2208614','2208964','2144245','1178121','2161899','2175445']:
    r=rows.get(q)
    if r: print(q,r['判定'],'旧=',r['旧值前80'])
