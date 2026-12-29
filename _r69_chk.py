# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
ids=[1896318,1937957,1938029,2082708,2082729,2082844,2082865,2255791]
for qid in ids:
    r=c.execute("SELECT id,seq,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: continue
    print("="*20,"#",r[0],"seq",r[1])
    print("stem:",(r[2] or "")[:70])
    print("ans:",repr(r[3]))
    print("ana:",(r[4] or "")[:90].replace("\n"," "))
c.close()
