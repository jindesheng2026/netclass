# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["2228615"]:
    r=cur.execute("""SELECT q.*,res.path FROM questions q LEFT JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} fin={r['is_final']}")
    print("PATH:",r["path"])
    print("STEM:",repr(r["stem"]))
    print("OPT :",repr(r["options"]))
    print("ANS :",repr(r["answer"]))
    print("ANA :",repr(r["analysis"]))
    print("IMG :",repr(r["images"]))
con.close()
