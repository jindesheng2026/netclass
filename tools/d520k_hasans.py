# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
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
        if flag=="stem_has_ans" and sev==2: b.append((r,detail))
print("sev2 共",len(b))
random.seed(11)
for r,detail in random.sample(b,25):
    print("#%d [%s] %s"%(r["id"],r["qtype"],detail[:34]))
    print("   干:",(r["stem"] or "").replace("\n"," ")[:52])
    print("   答:",(r["answer"] or "")[:24])
con.close()
