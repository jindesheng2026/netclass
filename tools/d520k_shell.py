# -*- coding: utf-8 -*-
import sqlite3, os, sys, random, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
b=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_has_ans" and "空壳占位" in detail: b.append(r)
print("空壳占位 共",len(b))
random.seed(23)
for r in random.sample(b,30):
    print("#%d [%s] 答:[%s] 析长%d | 干:%s"%(r["id"],r["qtype"],(r["answer"] or "")[:16],len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:40]))
con.close()
