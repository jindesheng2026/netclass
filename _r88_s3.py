# -*- coding: utf-8 -*-
import csv
rows=[r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\材料题尾板块标题候选_20261216.csv",encoding="utf-8-sig")) if r['inpool']=='1']
print("在池",len(rows))
for r in rows[:30]:
    print(r['id'],r['qtype'],"|末行:",r['tail'],"|",r['stem'][:42])
