# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    res=qa.check_q(d)
    if any(x[0]=="stem_long" for x in res): hit.append(r)
print("stem_long",len(hit))
print("学科",dict(collections.Counter(smap.get(x["resource_id"],"?") for x in hit)))
print("题型",dict(collections.Counter(x["qtype"] for x in hit)))
# 长度分布
import statistics
L=[len(qa._flat(x["stem"])) for x in hit]
print("长度 min/中位/max",min(L),int(statistics.median(L)),max(L))
# 吞下一题信号：题号行 1. 2. 或 下一题源标记
NEXT=re.compile(r"\n\s*(\d{1,3})\s*[．.、]")
swallow=[x for x in hit if NEXT.search(x["stem"] or "")]
print("含题号行(可能吞下一题)",len(swallow))
random.seed(7)
for x in random.sample(hit,min(20,len(hit))):
    n=len(qa._flat(x["stem"]))
    print("  #%d [%s|%s] %d字 ans=%s | %s"%(x["id"],x["qtype"],smap.get(x["resource_id"],"?"),n,"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "").replace("\n"," ")[:40]))
con.close()
