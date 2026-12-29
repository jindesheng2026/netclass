# -*- coding: utf-8 -*-
import sqlite3, os, re, json, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
KP=re.compile(r"^\s*考点\s*[:：]")
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    if KP.match(r["stem"] or ""):
        hit.append(r)
print("全库在池‘考点：’开头:",len(hit))
print("rid:",collections.Counter(r["resource_id"] for r in hit).most_common(10))
for r in hit[:20]:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    ae="答空" if not (r["answer"] or "").strip() else "答有"
    print("  #%d rid%d 选%d %s | %s"%(r["id"],r["resource_id"],len(opts),ae,(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
