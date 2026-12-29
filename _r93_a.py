# -*- coding: utf-8 -*-
import csv, collections, sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
OUT=r"E:\jin\netclass\data\export\_r93_同类候选_20261216.csv"
rows=list(csv.DictReader(open(OUT,encoding="utf-8-sig")))
a=[r for r in rows if r["reason"]=="运算符乱码Ä"]
print("Ä 族:",len(a))
for r in a:
    print(" #%s rid=%s [%s] %s"%(r["id"],r["rid"],r["field"],r["snippet"][:64]))
# 同卷重复核对
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for qid in ("1838921",):
    r=c.execute("select id,resource_id,seq,stem,answer from questions where id=?",(qid,)).fetchone()
    print("\n",dict(r) if r else "NF")
