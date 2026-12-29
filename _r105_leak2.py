# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
backfill={r['题目id'] for r in csv.DictReader(open(os.path.join(EXP,'_r105_B21回填候选_20261216.csv'),encoding='utf-8-sig'))}
for r in rows:
    if r['题目id'] in backfill:
        print(r['题目id'],r['桶'],r['年级'],r['处置动作'])
