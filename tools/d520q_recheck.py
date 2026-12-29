# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
sev1=collections.Counter(); sev2=collections.Counter(); tot=0
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        tot+=1
        if s==1: sev1[flag]+=1
        elif s==2: sev2[flag]+=1
print("在池",len(rows),"命中",tot)
print("sev1:",dict(sev1))
print("sev2:",dict(sev2.most_common()))
con.close()
