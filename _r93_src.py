# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
ids=[1924192,1896569,1839234,2112066,1876826,2259555,2259571,2147359,1869262]
ph=",".join("?"*len(ids))
rows=c.execute("select q.id,q.resource_id,q.seq,r.name,r.path,r.ext from questions q left join resources r on r.id=q.resource_id where q.id in (%s)"%ph,ids).fetchall()
for r in rows:
    print(r["id"],"rid",r["resource_id"],"seq",r["seq"])
    print("  ",(r["name"] or "")[:90])
    print("  ",(r["path"] or "")[:120])
