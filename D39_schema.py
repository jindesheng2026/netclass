# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
print('resources:',[r[1] for r in con.execute('PRAGMA table_info(resources)')])
print('q_review_log:',[r[1] for r in con.execute('PRAGMA table_info(q_review_log)')])
print(con.execute('SELECT DISTINCT code FROM q_review_log ORDER BY code').fetchall()[-15:])
con.close()
