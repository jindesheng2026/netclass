# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
sys.path.insert(0, r"E:\jin\netclass")
import config
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
ids=[429,432,490,630,631,632,633,634,432]
for qid in ids:
    r=c.execute("select id,resource_id,stem,answer,images from questions where id=?",(qid,)).fetchone()
    if not r: continue
    print("="*60); print(qid,"rid",r["resource_id"])
    print("stem:",(r["stem"] or "")[:110])
    print("ans:",(r["answer"] or "")[:30])
    print("imgs:",r["images"])
