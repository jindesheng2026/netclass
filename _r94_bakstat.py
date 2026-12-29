# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("SELECT id,field,old,new,ts FROM _r94_bak ORDER BY id,field").fetchall()
from collections import defaultdict
d=defaultdict(dict)
for r in rows: d[r["id"]][r["field"]]=(r["old"],r["new"])
print("备份行数:",len(rows))
for qid,fields in d.items():
    for f,(o,n) in fields.items():
        flag="改" if (o or "")!=(n or "") else "未变"
        print(f"#{qid} {f} {flag} old={len(o or '')}字 new={len(n or '')}字")
con.close()
