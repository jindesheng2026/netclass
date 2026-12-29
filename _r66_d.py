# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid in (197486,446401,1074424):
    r=c.execute("SELECT id,seq,qtype,analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("#",r[0],"seq",r[1],r[2])
    print("  ana尾:",repr((r[3] or "")[-80:]))
    print("  ans尾:",repr((r[4] or "")[-80:]))
c.close()
