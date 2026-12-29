# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
hit=collections.Counter(); sev1=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,sev,detail in qa.check_q(d):
        hit[(flag,sev)]+=1
        if sev==1: sev1.append((r["id"],r["resource_id"],flag,detail))
print("在池",len(rows))
for (f,s),c in hit.most_common(): print("  [%s] %-22s %d"%(s,f,c))
print("\nsev1 在池漏网",len(sev1))
for x in sev1[:20]: print("  ",x)
con.close()
