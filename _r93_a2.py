# -*- coding: utf-8 -*-
import csv, sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_r93_同类候选_20261216.csv",encoding="utf-8-sig")))
a=[r for r in rows if r["reason"]=="运算符乱码Ä"]
with open(r"E:\jin\netclass\data\export\_r93_Ä新定义符号候选_20261216.csv","w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["id","rid","seq","qtype","field","snippet"])
    for r in a: w.writerow([r["id"],r["rid"],r["seq"],r["qtype"],r["field"],r["snippet"]])
print("Ä 族导出:",len(a))
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for rid in (731045,731046):
    r=c.execute("select id,name,path,ext from resources where id=?",(rid,)).fetchone()
    print(dict(r) if r else (rid,"NF"))
