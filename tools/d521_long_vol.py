# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in [21761,9848]:
    vol=con.execute("SELECT id,seq,qtype,stem,answer FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    print("=== rid",rid,"卷内",len(vol),"题 ===")
    for x in vol:
        print("  #%d seq=%s [%s] ans=%s | %s"%(x["id"],x["seq"],x["qtype"],"有" if (x["answer"] or "").strip() else "空",(x["stem"] or "").replace("\n"," ")[:34]))
con.close()
