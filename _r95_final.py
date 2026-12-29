# -*- coding: utf-8 -*-
import sqlite3, csv, os
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); cur=con.cursor()
n=cur.execute("SELECT COUNT(*) FROM _r95_bak").fetchone()[0]
print("_r95_bak 行数",n)
for r in cur.execute("SELECT id,field,old,new FROM _r95_bak ORDER BY id,field"):
    print(" ",r[0],r[1],repr(r[2]),"->",repr(r[3]))
con.close()
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_r95_A档处置台账_20261216.csv",encoding="utf-8-sig")))
import collections
c=collections.Counter(r["处置结论"] for r in rows)
print("台账",len(rows),dict(c))
