# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
sev1=[]; sev2=collections.Counter()
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,sev,detail in qa.check_q(d):
        if sev==1: sev1.append((r["id"],r["resource_id"],flag,detail))
        else: sev2[flag]+=1
print("在池",len(rows),"sev1 命中",len(sev1))
for x in sev1[:30]: print("  #%d rid%d %s | %s"%x)
print("\nsev2 分布:",sev2.most_common(15))
con.close()
