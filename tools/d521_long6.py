# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,answer FROM questions WHERE pickable=1").fetchall()
NEXT=re.compile(r"\n\s*(\d{1,3})\s*[．.、]")
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    if any(x[0]=="stem_long" for x in qa.check_q(d)) and NEXT.search(r["stem"] or ""):
        hit.append(r)
for x in hit:
    vol=con.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq",(x["resource_id"],)).fetchall()
    print("=== #%d seq=%s rid=%s 卷内%d题 题干%d字"%(x["id"],x["seq"],x["resource_id"],len(vol),len(qa._flat(x["stem"] or ""))))
    for m in NEXT.finditer(x["stem"] or ""):
        print("    题号行 @%d: %s"%(m.start(),(x["stem"][m.start():m.start()+30]).replace("\n"," ")))
con.close()
