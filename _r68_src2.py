# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for rid in (741246,740417,740418,738576):
    r=c.execute("SELECT id,path,name,ext FROM resources WHERE id=?",(rid,)).fetchone()
    if r: print(rid,"|",r[2],"|",r[1],"| exists",os.path.exists(r[1] or ""))
# 同卷题数
for rid in (741246,740417,740418):
    n=c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?",(rid,)).fetchone()[0]
    print("rid",rid,"题数",n)
c.close()
