# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
buck={"missing_script":[],"stem_tail_open":[],"stem_has_ans":[]}
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag in buck and (flag!="stem_has_ans" or sev==0):
            buck[flag].append((r,sev,detail))
for f,lst in buck.items():
    print("\n==== %s 共%d ===="%(f,len(lst)))
    for r,sev,detail in lst:
        print("#%d rid=%s [%s/%s] sev%d %s"%(r["id"],r["resource_id"],r["qtype"],smap.get(r["resource_id"],""),sev,detail))
        print("  干:",(r["stem"] or "").replace("\n"," ")[:70])
        print("  答:",(r["answer"] or "").replace("\n"," ")[:30])
con.close()
