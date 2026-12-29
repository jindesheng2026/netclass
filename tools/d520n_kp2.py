# -*- coding: utf-8 -*-
import sqlite3, os, re, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
KPOINT=re.compile(r"^\s*考点\s*[:：]")
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>''").fetchall()
kp=[]
for r in rows:
    st=r["stem"] or ""
    if KPOINT.match(st):
        kp.append(r)
print("考点段共",len(kp))
for r in kp:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    ae="答空" if not (r["answer"] or "").strip() else "答有"
    xae="析空" if not (r["analysis"] or "").strip() else "析有"
    print("  #%d rid%d 选%d %s/%s | %s"%(r["id"],r["resource_id"],len(opts),ae,xae,(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
