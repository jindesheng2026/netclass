# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("=== 在池 active 标 ===")
for r in con.execute("""SELECT f.flag,f.sev,COUNT(*) c FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.active=1 AND q.pickable=1 GROUP BY f.flag,f.sev ORDER BY c DESC"""):
    print("  [%d] %-22s %d"%(r["sev"],r["flag"],r["c"]))
print("=== 池外 active 孤儿标 ===")
for r in con.execute("""SELECT f.flag,f.sev,COUNT(*) c FROM quality_flags f
LEFT JOIN questions q ON q.id=f.qid WHERE f.active=1 AND (q.pickable=0 OR q.id IS NULL) GROUP BY f.flag,f.sev ORDER BY c DESC"""):
    print("  [%d] %-22s %d"%(r["sev"],r["flag"],r["c"]))
con.close()
