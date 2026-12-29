# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,has_answer,pickable,is_final
  FROM questions WHERE stem LIKE '%正面朝上的次数一定是15%'""").fetchall()
for r in rows:
    print("="*80)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ha={r['has_answer']} pick={r['pickable']} fin={r['is_final']} ans={r['answer']!r}")
    print("OPT:",r["options"])
    print("STEM:",(r["stem"] or "")[:300])
con.close()
