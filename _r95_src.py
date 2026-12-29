# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ids=["1247533","1036556","1927497","2102431","1922976"]
for i in ids:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,r.path,r.name FROM questions q
        LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']}")
    print("  ",r["path"])
con.close()
