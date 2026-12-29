# -*- coding: utf-8 -*-
import csv, collections, sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
CSV=os.path.join(ROOT,"data","export","_r93_Ä新定义符号候选_20261216.csv")
rows=list(csv.DictReader(open(CSV,encoding="utf-8-sig")))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
by=collections.defaultdict(list)
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,qtype FROM questions WHERE id=?",(r["id"],)).fetchone()
    if q: by[r["field"]].append(q["id"])
for f,ids in by.items():
    print(f,len(ids),ids)
con.close()
