# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (732020,732902,732974,733079,738056):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print(rid, os.path.exists(r[0]) if r else 'NO', (r[0] if r else '')[-40:])
con.close()
