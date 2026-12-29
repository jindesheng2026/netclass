# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for t in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(t[0])
db.close()
