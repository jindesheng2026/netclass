# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for r in db.execute("SELECT code,action,COUNT(*) n FROM q_review_log GROUP BY code,action ORDER BY n DESC LIMIT 25"):
    print(tuple(r))
print('--- 样例 ---')
for r in db.execute("SELECT qid,rid,code,action,substr(detail,1,50) d,at FROM q_review_log ORDER BY id DESC LIMIT 8"):
    print(tuple(r))
db.close()
