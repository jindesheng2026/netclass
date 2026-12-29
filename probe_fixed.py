# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
cols=[r[1] for r in db.execute('PRAGMA table_info(questions)')]
print('COLS:',cols)
tabs=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print('TABLES:',tabs)
db.close()
