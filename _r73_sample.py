# -*- coding: utf-8 -*-
import csv, os, sqlite3, random
os.chdir(r"E:\jin\netclass")
rows=[x for x in csv.DictReader(open(r"data\export\题干半截悬空标点候选_20261216.csv",encoding="utf-8-sig")) if x['强候选']=='1']
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
random.seed(7)
for x in random.sample(rows,24):
    r=c.execute("SELECT stem,answer FROM questions WHERE id=?",(x['题id'],)).fetchone()
    print(f"#{x['题id']} {x['学科']} {x['题型']} len{x['长度']} 池{x['在池']} ans={x['答案']!r}")
    print("   ",(r['stem'] or "")[:90].replace("\n"," / "))
c.close()
