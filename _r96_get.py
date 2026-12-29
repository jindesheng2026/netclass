# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["1876991","1877066","2220920","2220946","1838921"]:
    r=cur.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print("="*90)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ans={r['answer']}")
    print("STEM:",r["stem"])
    if r["options"]: print("OPT:",r["options"])
    if r["analysis"]: print("ANA:",r["analysis"][:200])
con.close()
