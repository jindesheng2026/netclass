# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT stem,analysis FROM questions WHERE id=1923123").fetchone()
print('STEM repr:'); print(repr(r[0]))
print('ANA repr:'); print(repr(r[1]))
db.close()
