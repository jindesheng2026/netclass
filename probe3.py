# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for t in ('_pool_del_bak_full','q_review_log'):
    print('SCHEMA',t,[r[1] for r in db.execute('PRAGMA table_info(%s)'%t)])
db.close()
