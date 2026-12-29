# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
buck={"exp_flat":[],"line_break":[]}
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag in buck: buck[flag].append((r,detail))
random.seed(7)
for f in ("exp_flat","line_break"):
    lst=buck[f]; print("\n==== %s 共%d 抽25 ===="%(f,len(lst)))
    for r,detail in random.sample(lst,min(25,len(lst))):
        print("#%d [%s/%s] %s | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),detail[:22],(r["stem"] or "").replace("\n"," ")[:48]))
con.close()
