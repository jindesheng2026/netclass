# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT flag,sev,COUNT(*) n FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY n DESC").fetchall()
for r in rows:
    print("  sev%s %-26s %d"%(r["sev"],r["flag"],r["n"]))
con.close()
