# -*- coding: utf-8 -*-
import sqlite3, os, sys, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag in ("exp_flat","line_break"):
            hit.append((flag,r["id"],r["qtype"],d["_subject"],detail,(r["stem"] or ""),(r["answer"] or "")))
for f in ("exp_flat","line_break"):
    L=[x for x in hit if x[0]==f]
    print("\n==== %s n=%d 学科%s ===="%(f,len(L),collections.Counter(x[3] for x in L)))
    random.seed(21 if f=="exp_flat" else 23)
    for x in random.sample(L,min(8,len(L))):
        print("  #%d [%s|%s] %s"%(x[1],x[2],x[3],x[4][:40]))
        print("    干:",x[5].replace("\n"," ")[:70])
con.close()
