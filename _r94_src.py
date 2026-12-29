# -*- coding: utf-8 -*-
import sqlite3, os
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
r=cur.execute("SELECT q.id,q.resource_id,r.path,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",("1696682",)).fetchone()
print("rid",r["resource_id"]); print("path:",r["path"]); print("name:",r["name"])
print("exists:",os.path.exists(r["path"] or ""))
con.close()
