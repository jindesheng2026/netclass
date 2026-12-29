# -*- coding: utf-8 -*-
import csv, collections, sys
OUT=r"E:\jin\netclass\data\export\_r93_同类候选_20261216.csv"
rows=list(csv.DictReader(open(OUT,encoding="utf-8-sig")))
by=collections.defaultdict(list)
for r in rows: by[r["reason"]].append(r)
for reason,lst in by.items():
    print("="*70,reason,"n=",len(lst))
    for r in lst[:8]:
        print(" #%s [%s/%s] %s"%(r["id"],r["qtype"],r["field"],r["snippet"][:70]))
