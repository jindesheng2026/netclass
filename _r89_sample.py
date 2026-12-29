# -*- coding: utf-8 -*-
import csv, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base=r"E:\jin\netclass\data\export"
for fn,n in (("填空答案文字入空候选_20261216.csv",15),("答案图混入题干候选_20261216.csv",15),("连比分式两行散落候选_20261216.csv",15)):
    print("\n=====",fn,"=====")
    with open(rf"{base}\{fn}",encoding="utf-8-sig") as f:
        rd=list(csv.DictReader(f))
    for x in rd[:n]:
        print(x["id"],x["qtype"],x["pool"],"|ans=",x.get("answer",""),"|",x["stem"][:70])
