# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for r in db.execute("SELECT qid,rid,detail,uid,at FROM q_review_log WHERE code LIKE '%ORPHAN%' OR code='FLAGCLR' ORDER BY id DESC LIMIT 8"):
    print(r)
print('---1912396 log---')
for r in db.execute('SELECT code,action,detail,uid FROM q_review_log WHERE qid=1912396'):
    print(r)
db.close()
