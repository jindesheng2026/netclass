# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=1960658').fetchone()
for k in q.keys():
    v=q[k]
    print(k,'=',repr(v)[:200])
con.close()
