# -*- coding: utf-8 -*-
import csv, os, random, sqlite3
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r"data\export\答案等价副本候选_20261216.csv",encoding="utf-8-sig")))
random.seed(5)
for x in random.sample(rows,12):
    q=c.execute("SELECT answer FROM questions WHERE id=?",(x['题id'],)).fetchone()
    print(f"#{x['题id']} 池{x['在池']} {x['题型']} [{x['学科']}] {q['answer'][:55]}")
c.close()
