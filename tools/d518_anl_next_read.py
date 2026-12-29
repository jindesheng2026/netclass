# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[1570197,1960357,2090468,2133238,1192492,1562793,1843938,2123948,358619,2133693]
for i in ids:
    r=con.execute("SELECT id,resource_id,seq,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    if not r: continue
    print("\n===== #%d rid=%s seq=%s ====="%(r["id"],r["resource_id"],r["seq"]))
    print("干:",(r["stem"] or "")[:60].replace("\n"," "))
    print("答:",(r["answer"] or "")[:40].replace("\n"," "))
    print("析:",(r["analysis"] or ""))
con.close()
