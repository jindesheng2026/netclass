# -*- coding: utf-8 -*-
import sqlite3, os, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("bak rows:", c.execute("select count(*) from _r93_bak").fetchone()[0])
print("bak qids:", [r[0] for r in c.execute("select distinct id from _r93_bak order by id")])
d=r"E:\jin\netclass\data\export"
for f in sorted(os.listdir(d)):
    if f.startswith("_r93"):
        p=os.path.join(d,f); print(f, os.path.getsize(p))
