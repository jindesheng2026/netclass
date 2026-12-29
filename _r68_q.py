# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
 q.has_answer,q.pickable,q.is_final,r.path,r.name FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
 WHERE q.id=1968281""").fetchone()
for k,v in zip(["id","rid","seq","qtype","stem","opts","ans","ana","img","ha","pk","fin","path","name"],r):
    print(k,":",v)
print("源存在:",os.path.exists(r[12]) if r[12] else None)
# 同卷相邻题
rows=c.execute("SELECT id,seq,qtype,substr(stem,1,50),answer FROM questions WHERE resource_id=738576 ORDER BY seq").fetchall()
print("---同卷",len(rows))
for x in rows: print(f"#{x[0]} seq{x[1]} {x[2]} | {(x[3] or '')[:40]!r} | ans={(x[4] or '')[:20]!r}")
c.close()
