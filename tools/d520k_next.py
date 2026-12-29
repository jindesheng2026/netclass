# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
next1=[]; next2=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_next_q":
            (next1 if sev==1 else next2).append((r,detail))
print("stem_next_q sev1(非语英):",len(next1)," sev2(语英材料):",len(next2))
print("sev1 学科:",dict(collections.Counter(smap.get(r["resource_id"],"") for r,_ in next1)))
random.seed(197)
for r,detail in random.sample(next1,min(28,len(next1))):
    print("#%d [%s/%s] %s | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),detail[:26],(r["stem"] or "").replace("\n"," ")[:36]))
con.close()
