# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
for q in db.execute("SELECT id,stem,options,answer FROM questions WHERE resource_id=735246 ORDER BY id"):
    s=q['stem'] or ''
    if '方程组' in s or '=' in s and ('z' in s):
        print(q['id'],'|',s[:120],'|',(q['options'] or '')[:60],'| ans=',q['answer'])
db.close()
