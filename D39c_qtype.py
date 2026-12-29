# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for r in con.execute('SELECT qtype,COUNT(*) c FROM questions GROUP BY qtype ORDER BY c DESC'):
    print(r[0],r[1])
con.close()
