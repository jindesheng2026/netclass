# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in (2156075,2156508,2158272):
    r=con.execute("SELECT * FROM questions WHERE id=?",(i,)).fetchone()
    print("\n===== #%d rid=%s [%s] ====="%(r["id"],r["resource_id"],r["qtype"]))
    for f in ("stem","options","answer","analysis"):
        v=r[f] or ""
        if "【IMG:" in v: print(" [%s] %s"%(f,v))
con.close()
