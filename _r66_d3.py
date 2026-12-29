# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for qid in (1654170,1654208,1654355):
    r=c.execute("SELECT seq,qtype,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("#",qid,"seq",r[0],r[1],"| ana尾:",repr((r[2] or '')[-50:]))
c.close()
