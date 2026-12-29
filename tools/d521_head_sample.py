# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
heads=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(d["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception: continue
    if any(f=="img_head" for f,_,_ in res): heads.append(r)
samples=[]
for r in heads:
    mdir=os.path.join(ROOT,"data","media",str(r["resource_id"]))
    for f in ("stem","options","answer","analysis"):
        v=r[f]
        if not v or u"【IMG:" not in v: continue
        nv,k=img_guard.close_heads(v,mdir)
        if k and nv!=v: samples.append((r["id"],f,v[:55],nv[:55]))
random.seed(5)
for x in random.sample(samples,min(10,len(samples))):
    print(" #%d [%s]\n   旧:%s\n   新:%s"%(x[0],x[1],x[2],x[3]))
con.close()
