# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid in (287844,1337536,1609955,2153120,2237804,2238515):
    r=c.execute("SELECT id,seq,qtype,stem,answer,analysis,images,pickable,resource_id FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: print("#",qid,"不存在"); continue
    print("="*24,"#",r[0],"rid",r[8],"seq",r[1],r[2],"pk",r[7])
    print("stem:",r[3]); print("ans:",r[4]); print("ana:",(r[5] or "")[:60]); print("img:",r[6])
c.close()
