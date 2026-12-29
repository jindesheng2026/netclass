# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT f.flag,f.sev,COUNT(*) n,SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) inpool
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.active=1 GROUP BY f.flag,f.sev ORDER BY inpool DESC""").fetchall()
for r in rows:
    print("  %-24s sev%s 总%-6d 在池%-6d"%(r["flag"],r["sev"],r["n"],r["inpool"]))
con.close()
