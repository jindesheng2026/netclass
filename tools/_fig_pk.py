import sqlite3, csv, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\如图悬空_分级清单.csv", encoding="utf-8-sig")))
ids = [int(r["题id"]) for r in rows if r["依赖"]=="强"]
p1 = 0; p0 = 0; noans = 0
q = "SELECT id, pickable, has_answer FROM questions WHERE id IN (%s)" % ",".join("?"*len(ids))
for x in c.execute(q, ids):
    if x[1]==1: p1 += 1
    else: p0 += 1
    if not x[2]: noans += 1
print("强依赖 %d 题：pickable=1 %d / pickable=0 %d / has_answer=0 %d" % (len(ids), p1, p0, noans))
