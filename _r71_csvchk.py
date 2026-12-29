# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass\data\export")
with open("方程组题干残缺候选_20261216.csv",encoding="utf-8-sig") as f:
    rows=list(csv.DictReader(f))
ids={r['题id'] for r in rows}
inpool=sum(1 for r in rows if r['在池']=='1')
print("行",len(rows),"去重",len(ids),"在池",inpool,"本题1953034在内:","1953034" in ids)
