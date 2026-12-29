# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("=== 在池 active 标分布 ===")
for r in con.execute("""SELECT f.flag, f.sev, COUNT(*) c FROM quality_flags f
  JOIN questions q ON q.id=f.qid WHERE f.active=1 AND q.pickable=1
  GROUP BY f.flag,f.sev ORDER BY c DESC"""):
    print("  [%s] %-22s %d"%(r["sev"],r["flag"],r["c"]))
t=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("在池",t)
con.close()
