# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for rid in (739800,738590):
    r=c.execute("SELECT id,path,name,ext,parse_status,parse_msg FROM resources WHERE id=?",(rid,)).fetchone()
    print("="*60)
    for k in r.keys(): print(k,":",r[k])
c.close()
