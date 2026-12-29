# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
IDS=["1869238","1870210","2205672","1870918","2126602","1870921","2126604"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in IDS:
    r=cur.execute("SELECT id,resource_id,seq,qtype,has_answer,pickable,is_final,answer,stem,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print("="*80)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ha={r['has_answer']} pick={r['pickable']} fin={r['is_final']} ans={str(r['answer'])[:20]}")
    print("STEM:",(r["stem"] or "").replace("\n"," ")[:220])
    if r["analysis"]: print("ANA :",r["analysis"].replace("\n"," ")[:120])
con.close()
