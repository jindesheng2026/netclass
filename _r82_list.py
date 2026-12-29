# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for r in c.execute("SELECT id,seq,qtype,images,substr(stem,1,34) s FROM questions WHERE resource_id=739511 ORDER BY seq"):
    print(r['id'],r['seq'],r['qtype'],"|",r['images'],"|",(r['s'] or '').replace("\n"," "))
c.close()
