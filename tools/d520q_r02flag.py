# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); sys.path.insert(0,os.path.join(ROOT,"tools"))
import issue_scan as IS
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
L=[r for r in rows if (IS.py_r02_hold(r["stem"],r["answer"],r["analysis"]) if True else False)]
ids=[r["id"] for r in L]
ph=",".join("?"*len(ids))
fl=collections.Counter()
for r in con.execute("SELECT qid,flag,sev,active FROM quality_flags WHERE qid IN (%s)"%ph,ids):
    fl[(r["flag"],r["sev"],r["active"])]+=1
print("现有 flag:")
for k,n in fl.most_common(): print("  ",k,n)
print("无 flag 候选",len(ids)-sum(fl.values()))
con.close()
