# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["2104425","2146553","1854538"]:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,
        q.analysis,q.images,q.has_answer,q.opts_bad,q.pickable,q.is_final,res.path
        FROM questions q LEFT JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print("="*95)
    if not r: print(f"#{i} 缺题"); continue
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ha={r['has_answer']} opts_bad={r['opts_bad']} pick={r['pickable']} fin={r['is_final']}")
    print("PATH:",r["path"])
    print("STEM:",repr(r["stem"]))
    print("OPT :",repr(r["options"]))
    print("ANS :",repr(r["answer"]))
    print("ANA :",repr((r["analysis"] or "")[:600]))
    print("IMG :",repr(r["images"]))
con.close()
