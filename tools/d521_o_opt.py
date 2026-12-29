# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    fs=[x for x in qa.check_q(d) if x[0]=="opt_resid"]
    if fs:
        opts=json.loads(r["options"] or "[]")
        print("#%d rid=%s [%s] %s"%(r["id"],r["resource_id"],r["qtype"],fs[0][2][:30]))
        for o in opts: print("   ",repr(o[:70]))
con.close()
