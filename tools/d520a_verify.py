# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]; total=0
for r in rows:
    q=dict(r)
    findings=qa.check_q(q)
    for f,sev,det in findings:
        if f=="opt_resid":
            hit.append((r,det)); break
print("在池 opt_resid 命中:",len(hit),"/",len(rows))
random.seed(9)
for r,det in random.sample(hit,min(20,len(hit))):
    print("\n#%d [%s] %s"%(r["id"],r["qtype"],det))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:30])
    print("  选:",(r["options"] or "")[:80])
con.close()
