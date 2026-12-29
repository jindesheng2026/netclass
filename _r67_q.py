# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
 q.has_answer,q.pickable,q.is_final,r.path,r.name FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
 WHERE q.id=2109015""").fetchone()
for k,v in zip(["id","rid","seq","qtype","stem","opts","ans","ana","img","ha","pk","fin","path","name"],r):
    print(k,":",v)
print("源存在:",os.path.exists(r[12]) if r[12] else None)
c.close()
