# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("""SELECT q.*,r.name,r.path FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(1283556,)).fetchone()
if not r: print("NOT FOUND"); c.close(); sys.exit()
for k in r.keys():
    v=r[k]
    if v is not None and str(v)!="":
        print(f"[{k}] {v}")
c.close()
