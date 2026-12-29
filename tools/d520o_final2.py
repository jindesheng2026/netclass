# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
left=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
print("opt_resid 在池剩余",len(left))
for r in left:
    print("  #%d | %s"%(r["id"],(r["options"] or "")[:60]))
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
pool=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("总",tot,"在池",pool,"池外",tot-pool)
con.close()
