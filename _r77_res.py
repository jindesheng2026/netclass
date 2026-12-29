# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for rid in (738040,27562):
    r=c.execute("SELECT id,path,name,ext,parse_status FROM resources WHERE id=?",(rid,)).fetchone()
    print(dict(r) if r else rid)
c.close()
