# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=1)
for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(r[0])
c.close()
