# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    out=qa.c_stem_has_ans(d,{"subject":d["_subject"]})
    if out and out.get("patch"):
        print("#%d sev patch=%s"%(r["id"],json.dumps(out["patch"],ensure_ascii=False)[:160]))
con.close()
