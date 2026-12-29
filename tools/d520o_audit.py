# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("在池 active flag 分布（sev2/warn 留档桶）:")
for r in con.execute("""
  SELECT f.flag,f.sev,COUNT(*) c FROM quality_flags f
  JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND q.pickable=1
  GROUP BY f.flag,f.sev ORDER BY c DESC"""):
    print("  sev%s %-28s %d"%(r["sev"],r["flag"],r["c"]))
con.close()
