# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["2216282"]:
    r=cur.execute("SELECT id,resource_id,seq,answer,stem,options,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} ans={r['answer']}")
    print("ANA:",(r["analysis"] or "")[:400])
# 同题：一元一次方程 (m+1)x 2m
print("---- 一元一次方程 m+1 同题 ----")
for r in cur.execute("SELECT id,resource_id,seq,answer,stem FROM questions WHERE stem LIKE '%m+1%x%一元一次方程%' OR stem LIKE '%(m+1)x%'").fetchall():
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} ans={str(r['answer'])[:16]} :: {r['stem'][:70]}")
con.close()
