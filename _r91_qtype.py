# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
for rid in (737990,27723):
    print("== rid",rid)
    for r in c.execute("SELECT qtype,COUNT(*) n FROM questions WHERE resource_id=? GROUP BY qtype",(rid,)):
        print("  ",r["qtype"],r["n"])
c.close()
