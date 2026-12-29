# -*- coding: utf-8 -*-
import csv, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base=r"E:\jin\netclass\data\export"
for fn,n in (("选项串入下题残文候选_20261216.csv",15),("向量记号散落候选_20261216.csv",15)):
    print("\n=====",fn,"=====")
    with open(rf"{base}\{fn}",encoding="utf-8-sig") as f:
        rd=list(csv.DictReader(f))
    for x in rd[:n]:
        print(x["id"],x["pool"],"|ans=",x.get("answer",""),"|",x.get("option",x.get("stem",""))[:70])
