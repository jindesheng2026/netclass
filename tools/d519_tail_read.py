# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[152990,1278822,2174074,2182565,2208889,2235550]
for i in ids:
    r=con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    if not r: continue
    print("\n===== #%d rid=%s seq=%s [%s] ====="%(r["id"],r["resource_id"],r["seq"],r["qtype"]))
    print("干:",(r["stem"] or ""))
    print("答:",repr((r["answer"] or "")[:60]))
    print("析:",(r["analysis"] or "")[:120].replace("\n"," "))
con.close()
