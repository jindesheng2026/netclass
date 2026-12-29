# -*- coding: utf-8 -*-
import sqlite3, json
DB=r"E:\jin\netclass\data\app.db"
ids=["1680999","1968281","1271974","1272093","1282443","1292774","1291840","1846805","1864612","1968495","1288704"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
for i in ids:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
        r.path,r.name,r.ext FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    if not r: print("#",i,"不存在\n"); continue
    print("="*100)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} qtype={r['qtype']}")
    print("源卷:",r["name"],r["path"])
    print("STEM:",r["stem"])
    print("OPTIONS:",r["options"])
    print("ANSWER:",r["answer"])
    print("ANALYSIS:",r["analysis"])
    print("IMAGES:",r["images"])
con.close()
