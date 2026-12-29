# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,seq,qtype,answer,stem FROM questions WHERE resource_id=739420 ORDER BY seq").fetchall()
print("rid 739420 题数",len(rows))
for r in rows:
    print("  #%d seq=%s [%s] 答:%s | %s"%(r["id"],r["seq"],r["qtype"],(r["answer"] or "")[:8],(r["stem"] or "").replace("\n"," ")[:30]))
con.close()
