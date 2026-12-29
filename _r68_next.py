# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid in (1968282,1968280):
    r=c.execute("SELECT id,seq,qtype,stem,options,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*20,"#",r[0],"seq",r[1],r[2])
    print("stem:",r[3]); print("ans:",r[5]); print("ana:",(r[6] or "")[:80]); print("img:",r[7])
c.close()
