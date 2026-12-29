# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag=="stem_long":
            hit.append((r["id"],r["qtype"],d["_subject"],len(qa._flat(r["stem"] or "")),detail,(r["stem"] or ""),(r["answer"] or "")))
print("stem_long",len(hit),"学科",collections.Counter(x[2] for x in hit))
print("数学/科学/物理/化学 命中:")
for x in hit:
    if x[2] in ("数学","物理","化学","科学","数学(初中)"):
        print("  #%d [%s] %d字 答:%s | %s"%(x[0],x[1],x[3],x[6][:12],x[5].replace("\n"," ")[:40]))
random.seed(17)
for x in random.sample(hit,min(14,len(hit))):
    print("\n#%d [%s|%s] %d字 答:%s"%(x[0],x[1],x[2],x[3],x[6][:14]))
    print("  ",x[5].replace("\n"," ⏎ ")[:120])
con.close()
