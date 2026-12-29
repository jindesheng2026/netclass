# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["2220920","2220946"]:
    r=cur.execute("SELECT stem,analysis,answer,opts_bad,pickable,is_final FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{i} ans={r['answer']} opts={r['opts_bad']} pick={r['pickable']} final={r['is_final']}")
    print("  stem:",r["stem"])
    print("  ana :",(r["analysis"] or "").replace("\n"," | "))
def q(s): return cur.execute(s).fetchone()[0]
print("total",q("SELECT COUNT(*) FROM questions"),"opts1",q("SELECT COUNT(*) FROM questions WHERE opts_bad=1"),"pick1",q("SELECT COUNT(*) FROM questions WHERE pickable=1"))
con.close()
