# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
rows=con.execute("SELECT qid,COUNT(*) c FROM q_review_log WHERE code='D39-FIX-MISMATCH' GROUP BY qid ORDER BY qid").fetchall()
print('distinct qid',len(rows))
for q,c in rows:
    if c>1: print('重复',q,c)
print('qids',[r[0] for r in rows])
con.close()
