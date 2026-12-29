# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,name,path,grade,subject,edition FROM resources WHERE id=737818").fetchone()
for k in r.keys(): print(k,"=",r[k])
c.close()
