# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 各 flag 分布
rows=con.execute("""SELECT f.flag, f.active, q.pickable, COUNT(*) c
 FROM quality_flags f JOIN questions q ON q.id=f.qid
 GROUP BY f.flag,f.active,q.pickable ORDER BY f.flag""").fetchall()
for r in rows:
    print("%-26s active=%d 池=%d  %d"%(r["flag"],r["active"],r["pickable"],r["c"]))
con.close()
