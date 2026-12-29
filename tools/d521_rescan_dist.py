# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
cnt=collections.Counter(); sev=collections.defaultdict(set)
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception: continue
    for f,s,_ in res:
        cnt[f]+=1; sev[f].add(s)
print("在池",len(rows))
for f,n in cnt.most_common():
    print("  %-18s %5d  sev=%s"%(f,n,sorted(sev[f])))
con.close()
