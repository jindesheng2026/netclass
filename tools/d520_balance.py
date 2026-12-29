# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("总:",tot," 在池:",inb," 池外:",tot-inb)
print("\n-- 在池 active flag 分布 --")
for r in con.execute("""SELECT f.flag,COUNT(*) c FROM quality_flags f
  JOIN questions q ON q.id=f.qid WHERE f.active=1 AND q.pickable=1
  GROUP BY f.flag ORDER BY c DESC"""):
    print("  %-26s %d"%(r["flag"],r["c"]))
con.close()
