# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for r in c.execute("SELECT id,seq,qtype,has_answer,pickable,substr(stem,1,34) s FROM questions WHERE resource_id=738040 ORDER BY seq,id"):
    print(f"seq{r['seq']:>3} #{r['id']} {r['qtype']:<7} ans={r['has_answer']} pk={r['pickable']} {(r['s'] or '')[:34]}")
c.close()
