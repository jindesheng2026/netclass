# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT f.flag, f.sev,
  SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) in_pool,
  SUM(CASE WHEN q.pickable=0 THEN 1 ELSE 0 END) out_pool,
  COUNT(*) n
  FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
  WHERE f.active=1 GROUP BY f.flag,f.sev ORDER BY n DESC""").fetchall()
for r in rows:
    print("sev%s %-24s 在池=%-6d 池外=%-6d 总=%d"%(r["sev"],r["flag"],r["in_pool"] or 0,r["out_pool"] or 0,r["n"]))
con.close()
