# -*- coding: utf-8 -*-
import sqlite3, csv, os, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
CSV=os.path.join(ROOT,"data","export","_r93_Ä新定义符号候选_20261216.csv")
rows=list(csv.DictReader(open(CSV,encoding="utf-8-sig")))
print("台账条数",len(rows))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
by=collections.defaultdict(list)
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE id=?",(r["id"],)).fetchone()
    if not q: print("缺题",r["id"]); continue
    by[q["resource_id"]].append(q)
print("涉及卷数",len(by))
for rid,qs in sorted(by.items(),key=lambda x:-len(x[1])):
    nm=cur.execute("SELECT name FROM resources WHERE id=?",(rid,)).fetchone()
    print(f"rid={rid} 题{len(qs)}  {(nm['name'] if nm else '')[:50]}")
con.close()
