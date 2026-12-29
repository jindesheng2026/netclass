# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
for r in c.execute("SELECT qtype,COUNT(*) n FROM questions GROUP BY qtype ORDER BY n DESC"):
    print(r[0],r[1])
# 本题 sub/src_seq
r=c.execute("SELECT sub,src_seq,seq,score,points FROM questions WHERE id=1949183").fetchone()
print("本题 sub/src_seq/seq/score/points:",r)
c.close()
