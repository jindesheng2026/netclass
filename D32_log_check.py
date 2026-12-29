# -*- coding: utf-8 -*-
import sqlite3, os, sys, glob, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
print('--- q_review_log d32 ---')
for r in db.execute("SELECT qid,rid,code,action,detail,at FROM q_review_log WHERE uid='d32' ORDER BY qid"):
    print(r)
print('--- backup dir ---')
d=os.path.join(ROOT,'data','backup','d32_20261223_105011')
print('exists',os.path.isdir(d),'files',len(glob.glob(d+'/*.json')))
db.close()
