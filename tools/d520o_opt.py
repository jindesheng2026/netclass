# -*- coding: utf-8 -*-
import sqlite3, os, json, csv, random, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.options,q.answer,q.analysis,f.detail
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
print("opt_resid 在池",len(rows))
random.seed(201)
for r in random.sample(rows,30):
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    print("  #%d rid%d [%s] 选%d | %s || opts=%s"%(r["id"],r["resource_id"],r["qtype"],len(opts),(r["stem"] or "").replace("\n"," ")[:26],(r["options"] or "")[:40]))
con.close()
