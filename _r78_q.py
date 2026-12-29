# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for q in (1956824,1291840):
    r=c.execute("""SELECT q.*,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(q,)).fetchone()
    print("="*72)
    for k in ("id","resource_id","seq","qtype","stem","options","answer","analysis","images","has_answer","pickable","is_final","opts_bad","kp","name"):
        v=r[k]
        if v is not None and str(v)!="":
            print(f"[{k}] {v}")
c.close()
