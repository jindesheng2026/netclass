# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in [23309,23306,23309]:
    rows=con.execute("SELECT id,qtype,stem,answer,pickable FROM questions WHERE resource_id=? ORDER BY id",(rid,)).fetchall()
    print("\nrid=%s 共 %d 题, 在池 %d"%(rid,len(rows),sum(1 for x in rows if x["pickable"]==1)))
    for r in rows[:12]:
        print("  #%d [%s] pick=%d A=%s S=%s"%(r["id"],r["qtype"],r["pickable"],bool((r["answer"] or "").strip()),(r["stem"] or "")[:38].replace("\n"," ")))
con.close()
