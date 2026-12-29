# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,path,name,ext,dup_of,parse_status,parse_msg,parser_ver FROM resources WHERE id=740276").fetchone()
for k in r.keys(): print(k,":",r[k])
c.close()
