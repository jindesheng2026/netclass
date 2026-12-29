# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
C=[1563824,319522,599208,600514,605429,615261,616277]
for i in C:
    r=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print("=== #%d rid=%s [%s]"%(i,r["resource_id"],r["qtype"]))
    print("  ans:",repr((r["answer"] or "")[:120]))
    print("  ana:",repr((r["analysis"] or "")[:120]))
con.close()
