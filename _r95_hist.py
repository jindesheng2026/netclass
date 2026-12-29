# -*- coding: utf-8 -*-
import sqlite3, csv, collections
DB=r"E:\jin\netclass\data\app.db"
CSV=r"E:\jin\netclass\data\export\_p07_回源台账_20261216.csv"
rows=list(csv.DictReader(open(CSV,encoding="utf-8-sig")))
print("台账列:",list(rows[0].keys()),"行数",len(rows))
by=collections.defaultdict(list)
for r in rows: by[r["档位"]].append(r["id"])
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for grade,ids in by.items():
    stat=collections.Counter()
    for i in ids:
        r=cur.execute("SELECT opts_bad,pickable,is_final FROM questions WHERE id=?",(i,)).fetchone()
        if r: stat[(r["opts_bad"],r["pickable"],r["is_final"])]+=1
    print(grade, len(ids), dict(stat))
con.close()
