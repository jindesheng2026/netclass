# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.options,q.answer,
 q.analysis,q.images,q.has_answer,q.pickable,q.is_final,q.opts_bad,q.cond_bad,r.name,r.path,r.grade,r.subject
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1953034""").fetchone()
if not r:
    print("NOT FOUND"); c.close(); sys.exit()
for k in r.keys():
    v=r[k]
    if isinstance(v,str) and len(v)>400: v=v[:400]+'…'
    print(f"{k} = {v!r}")
c.close()
