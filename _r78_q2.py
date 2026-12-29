# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for q in (2199910,):
    r=c.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    for k in r.keys():
        v=r[k]
        if v is not None and str(v)!="":
            print(f"[{k}] {v}")
c.close()
