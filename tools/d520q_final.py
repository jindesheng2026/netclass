# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
t=con.execute("SELECT COUNT(*) n FROM questions").fetchone()["n"]
p=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1").fetchone()["n"]
bak=con.execute("SELECT COUNT(*) n FROM _d518_bak").fetchone()["n"]
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
s1=collections.Counter();s2=collections.Counter()
for r in rows:
    d=dict(r);d["_subject"]=smap.get(r["resource_id"],"")
    for f,s,_ in qa.check_q(d):
        if s==1:s1[f]+=1
        elif s==2:s2[f]+=1
print("总",t,"在池",p,"池外",t-p,"备份",bak)
print("sev1",dict(s1))
print("sev2",dict(s2.most_common()))
con.close()
