# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
r=c.execute("SELECT id,path,name,ext,grade,subject,chapter,unit FROM resources WHERE id=738463").fetchone()
print(r)
c.close()
