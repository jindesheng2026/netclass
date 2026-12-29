# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); sys.path.insert(0,os.path.join(ROOT,"tools"))
import issue_scan as IS
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
groups={"R01":[],"R04":[]}
for r in rows:
    if IS.py_frag_111(r["stem"],r["answer"],r["analysis"]): groups["R01"].append(r["id"])
    if IS.py_ana_dup(r["stem"],r["answer"],r["analysis"]): groups["R04"].append(r["id"])
for code,ids in groups.items():
    ph=",".join("?"*len(ids))
    fl=collections.Counter()
    for r in con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid IN (%s)"%ph,ids):
        fl[(r["flag"],r["sev"],r["active"])]+=1
    print("\n",code,"n=",len(ids))
    for k,n in fl.most_common(): print("  ",k,n)
con.close()
