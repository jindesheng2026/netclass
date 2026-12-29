# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[153051,153193,153200,153597,1571924,1571509,1571549,1571615,77009,174575]
for qid in ids:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    lg=con.execute("SELECT code,uid FROM q_review_log WHERE qid=? ORDER BY at DESC LIMIT 1",(qid,)).fetchone()
    print(qid,q['qtype'],'ha',q['has_answer'],'ans=',repr(q['answer']),lg['code'],lg['uid'])
con.close()
