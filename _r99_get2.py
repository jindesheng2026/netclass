# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
IDS=["1872063","1842114","1846369"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in IDS:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,
        q.analysis,q.images,q.has_answer,q.opts_bad,q.cond_bad,q.pickable,q.is_final,q.txt_bad,
        res.path,res.name FROM questions q LEFT JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print("="*90)
    if not r: print(f"#{i} 库内缺题"); continue
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ha={r['has_answer']} opts={r['opts_bad']} cond={r['cond_bad']} pick={r['pickable']} fin={r['is_final']} txt={r['txt_bad']}")
    print("PATH:",r["path"])
    print("STEM:",r["stem"])
    print("OPT :",r["options"])
    print("ANS :",r["answer"])
    print("ANA :",(r["analysis"] or "")[:500])
    print("IMG :",r["images"])
con.close()
