# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,sev,detail in qa.check_q(d):
        if flag=="opt_resid":
            print("#%d rid%d | %s"%(r["id"],r["resource_id"],detail))
            print("   opts:",(r["options"] or "")[:80])
con.close()
