# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
tot=con.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
cur=con.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE '%{%' AND LENGTH(analysis)>10").fetchone()[0]
lg=con.execute("SELECT COUNT(*),COUNT(DISTINCT qid) FROM q_review_log WHERE code='D39-FIX-MISMATCH'").fetchone()
print('has_answer',tot,'花括号碎片(粗LIKE)',cur,'日志条数/题数',lg[0],lg[1])
con.close()
