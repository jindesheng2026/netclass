# -*- coding: utf-8 -*-
import sqlite3, os, json, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.options,f.detail FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
print("剩余",len(rows))
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    print("  #%d rid%d 选%d | %s"%(r["id"],r["resource_id"],len(opts),(r["options"] or "")[:50]))
con.close()
