# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass\data\export")
for fn in ("solve混入填空候选_20261216.csv","解析末行标题残文候选_20261216.csv","solve混入填空_本卷台账_20261216.csv"):
    with open(fn,encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    ids={r['题id'] for r in rows}
    inpool=sum(1 for r in rows if r['在池']=='1')
    print(fn,"行",len(rows),"去重",len(ids),"在池",inpool,"本题1949183:",'1949183' in ids)
