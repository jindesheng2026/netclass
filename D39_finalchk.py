# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
n=con.execute("SELECT COUNT(DISTINCT qid) FROM q_review_log WHERE code='D39-FIX-MISMATCH'").fetchone()[0]
print('留痕 distinct qid:',n)
QIDS=[1960658,1960524,1961193,1946858,1881683,1879452,1914481,1858333,1881902,1860381,1857021,1947090,1951844,1950379,1946895,1950388,1952840,1964791,1947138,1947139,2228508,1946993,1901125,1901128,1851311,1851312,1851313,1851314,1851316,1851319]
ph=','.join('?'*len(QIDS))
bad=con.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND (answer='' OR answer IS NULL OR analysis IS NULL OR length(analysis)<30)",QIDS).fetchone()[0]
print('未闭环题数:',bad)
s=open(r'E:\jin\netclass\解析规则.md',encoding='utf-8').read()
print('台账 §215.48 存在:', '### 215.48' in s)
con.close()
