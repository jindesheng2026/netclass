# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    for f,sev,det in qa.check_q(dict(r)):
        if f=="opt_bad": hit.append((r,sev,det)); break
print("opt_bad 命中:",len(hit))
print("sev:",dict(collections.Counter(s for _,s,_ in hit)))
print("抽空标号:",sum(1 for _,_,d in hit if "抽空" in d))
random.seed(5)
for r,sev,det in random.sample(hit,min(15,len(hit))):
    print("\n#%d sev%d %s\n  干:%s"%(r["id"],sev,det,(r["stem"] or "").replace("\n"," ")[:60]))
con.close()
