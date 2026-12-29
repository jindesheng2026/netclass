# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
buckets={"opt_resid":[],"stem_tail_open":[]}
for r in rows:
    d=dict(r); d["_subject"]=smap.get(d["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception: continue
    for f,sev,detail in res:
        if f in buckets: buckets[f].append((r,detail))
for b,items in buckets.items():
    print("=== %s %d ==="%(b,len(items)))
    for r,detail in items:
        print("  #%d rid=%s [%s] %s"%(r["id"],r["resource_id"],r["qtype"],detail or ""))
        print("    stem:",(r["stem"] or "").replace("\n"," ")[:50])
con.close()
