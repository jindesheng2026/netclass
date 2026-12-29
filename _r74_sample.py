# -*- coding: utf-8 -*-
import csv, os, sqlite3, random, re
os.chdir(r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\选项混入页眉页码残文候选_20261216.csv",encoding="utf-8-sig")))
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 含页眉硬词的子集
HARD=re.compile(r"第\s*\d+\s*页|共\s*\d+\s*页|微信|公众号|资料库|\.pdf|分层练习|一课一练")
hard=[x for x in rows if HARD.search(x['命中选项'])]
print("硬词子集",len(hard))
for x in random.sample(hard,min(20,len(hard))):
    print(f"#{x['题id']} {x['学科']} 池{x['在池']} | {x['命中选项'][:70]}")
c.close()
