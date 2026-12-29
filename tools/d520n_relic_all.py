# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,sev,detail in qa.check_q(d):
        if flag=="relic_stem":
            hit.append((r["id"],r["resource_id"],sev,detail,(r["stem"] or "")[:30]))
print("check_q relic_stem 命中:",len(hit))
# 已有 active relic_stem 的
flagged={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE flag='relic_stem' AND active=1")}
new=[h for h in hit if h[0] not in flagged]
print("未挂标:",len(new))
for h in new[:25]: print("  #%d rid%d sev%s | %s"%(h[0],h[1],h[2],h[4]))
con.close()
