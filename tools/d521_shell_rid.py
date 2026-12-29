# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in [29512,36342,21252]:
    rows=con.execute("SELECT id,seq,qtype,answer,stem FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    print("=== rid %s 题数 %d ==="%(rid,len(rows)))
    for r in rows[:12]:
        print("  #%d seq=%s [%s] ans=%s | %s"%(r["id"],r["seq"],r["qtype"],"有" if (r["answer"] or "").strip() else "空",(r["stem"] or "").replace("\n"," ")[:34]))
con.close()
