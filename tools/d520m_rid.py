# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (14679,17028,17372):
    qs=con.execute("SELECT id,seq,qtype,pickable,substr(stem,1,30) s FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    print("\nrid=%s 题数%d 在池%d"%(rid,len(qs),sum(1 for q in qs if q["pickable"]==1)))
    for q in qs[:6]: print("  seq%s #%d [%s] pick=%d %s"%(q["seq"],q["id"],q["qtype"],q["pickable"],q["s"]))
con.close()
