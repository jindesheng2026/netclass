# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
q="""SELECT f.flag,f.sev,COUNT(*) n,
SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) in_pool
FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
WHERE f.active=1 GROUP BY f.flag,f.sev ORDER BY n DESC"""
for r in c.execute(q):
    print("%-22s sev%s n=%4d 在池=%4d"%(r["flag"],r["sev"],r["n"],r["in_pool"]))
c.close()
