# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("SELECT id,path,name,ext,dup_of,quality,parse_status,parse_msg,parser_ver FROM resources WHERE id=738083").fetchone()
print(r)
if r and r[1]:
    print("exists:",os.path.exists(r[1]))
c.close()
