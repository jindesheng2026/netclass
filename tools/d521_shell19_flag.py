# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=[174478,174520,284819,337084,453915,606003,1563824,2232828,200736,223126,319522,337441,599208,600514,605271,605429,615261,616277,1546579]
active={}
for i in IDS:
    active[i]=[f[0] for f in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(i,))]
for i in IDS:
    r=con.execute("SELECT id,qtype,answer,analysis,stem FROM questions WHERE id=?",(i,)).fetchone()
    if not r: continue
    ans=(r["answer"] or "").strip(); ana=(r["analysis"] or "").strip()
    print(" #%d [%s] ans=%s ana=%s 标=%s"%(r["id"],r["qtype"],"有" if ans else "空","有" if ana else "空",active.get(i,[])))
con.close()
