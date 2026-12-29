# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
 q.has_answer,q.pickable,q.is_final,opts_bad,r.path,r.name FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
 WHERE q.id=1949183""").fetchone()
if not r:
    print("不存在"); c.close(); sys.exit()
for k,v in zip(["id","rid","seq","qtype","stem","opts","ans","ana","img","ha","pk","fin","ob","path","name"],r):
    print(k,":",v)
print("源存在:",os.path.exists(r[13]) if r[13] else None)
# 同卷相邻
rows=c.execute("SELECT id,seq,qtype,substr(stem,1,40),answer FROM questions WHERE resource_id=? ORDER BY seq",(r[1],)).fetchall()
print("---同卷",len(rows))
for x in rows: print(f"#{x[0]} seq{x[1]} {x[2]} | {(x[3] or '')[:34]!r} | ans={(x[4] or '')[:18]!r}")
c.close()
