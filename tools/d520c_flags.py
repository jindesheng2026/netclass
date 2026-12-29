# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for r in con.execute("SELECT flag,sev,COUNT(*) c FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY c DESC"):
    print("%-24s sev%s %d"%(r["flag"],r["sev"],r["c"]))
con.close()
