# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[1202729,1196197,2211378,2144593,1038586,1853474,535083,1069106]
for i in ids:
    r=con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,options FROM questions WHERE id=?",(i,)).fetchone()
    if not r: continue
    print("\n===== #%d rid=%s seq=%s [%s] ====="%(r["id"],r["resource_id"],r["seq"],r["qtype"]))
    print("干:",(r["stem"] or ""))
    print("答:",repr(r["answer"]))
    print("析:",(r["analysis"] or "")[:60].replace("\n"," "))
con.close()
