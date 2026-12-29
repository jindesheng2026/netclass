# -*- coding: utf-8 -*-
import csv, os, sqlite3, random
os.chdir(r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\题干挂整页跨题大图候选_20261216.csv",encoding="utf-8-sig")))
random.seed(7)
for x in random.sample(rows,12):
    first=x['大图'].split(",")[0].split()[0]
    fp=os.path.join(r"data\media",x['卷id'],first)
    print(f"#{x['题id']} 池{x['在池']} {x['题型']} {x['大图'][:50]} exists={os.path.exists(fp)}")
