# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (1271974,1272093):
    r=c.execute("SELECT id,stem,images FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*25,qid)
    print("STEM repr:"); print(repr(r['stem']))
    print("IMAGES:",r['images'])
c.close()
