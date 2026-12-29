# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\选项混入页眉页码残文候选_20261216.csv",encoding="utf-8-sig")))
for x in rows:
    if x['学科'] not in ("数学","物理","化学"):
        print(f"#{x['题id']} {x['学科']} 池{x['在池']} | {x['命中选项'][:80]}")
