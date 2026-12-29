# -*- coding: utf-8 -*-
import sqlite3, sys, os
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for rid in (740066,):
    r=c.execute("select id,path,name,ext from resources where id=?",(rid,)).fetchone()
    print(dict(r))
    print("exists:", os.path.exists(r["path"]))
