# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.row_factory=sqlite3.Row
r=c.execute("SELECT * FROM questions WHERE id=1949183").fetchone()
for k in r.keys():
    v=r[k]
    if isinstance(v,str) and len(v)>200: v=v[:200]+'…'
    print(f"{k} = {v!r}")
c.close()
