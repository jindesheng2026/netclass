# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=1)
print([r[1] for r in c.execute('PRAGMA table_info(resources)')])
for r in c.execute('SELECT id,name,ext,path FROM resources WHERE id IN (44688,40920,20229)'):
    print(r)
c.close()
