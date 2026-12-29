# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
# 既有 active 标
flagged=set(r[0] for r in con.execute("SELECT qid FROM quality_flags WHERE active=1"))
hit=collections.defaultdict(list)
sev1_unflag=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"]}
    for flag,sev,detail in qa.check_q(q):
        hit[(flag,sev)].append(r)
        if sev==1 and r["id"] not in flagged:
            sev1_unflag.append((r,flag,detail))
print("=== 在池 check_q 命中（flag,sev: 条数）===")
for (f,s),rs in sorted(hit.items(),key=lambda x:-len(x[1])):
    print("%-20s sev%d  %d"%(f,s,len(rs)))
print("\nsev1 未挂 active 标:",len(sev1_unflag))
by=collections.Counter(x[1] for x in sev1_unflag)
print("分布:",dict(by))
random.seed(191)
for r,flag,detail in random.sample(sev1_unflag,min(25,len(sev1_unflag))):
    print("#%d [%s] %s | %s"%(r["id"],r["qtype"],flag,detail[:30]))
    print("    ",(r["stem"] or "").replace("\n"," ")[:40])
con.close()
