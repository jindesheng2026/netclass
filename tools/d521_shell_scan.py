# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
subj=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=subj.get(r["resource_id"],"")
    res=qa.check_q(d)
    if any(x[0]=="stem_pure_shell" for x in res):
        hit.append(r)
print("stem_pure_shell 命中",len(hit))
print("题型",dict(collections.Counter(x["qtype"] for x in hit)))
print("学科",dict(collections.Counter(subj.get(x["resource_id"],"?") for x in hit)))
for x in hit:
    print("  #%d [%s|%s] ans=%s | [%s]"%(x["id"],x["qtype"],subj.get(x["resource_id"],"?"),"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "")[:38]))
con.close()
