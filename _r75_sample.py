# -*- coding: utf-8 -*-
import csv, os, sqlite3, random
os.chdir(r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\参考数据根式丢失候选_20261216.csv",encoding="utf-8-sig")))
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
random.seed(11)
for x in random.sample(rows,18):
    r=c.execute("SELECT stem,answer FROM questions WHERE id=?",(x['题id'],)).fetchone()
    print(f"#{x['题id']} 池{x['在池']} 裸[{x['裸数字']}]")
    print("   ",x['参考段'][:80])
c.close()
