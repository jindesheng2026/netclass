# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (1403,1448,1467,1640):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print(rid, os.path.exists(r[0]) if r else 'NO', r[0] if r else '')
con.close()
