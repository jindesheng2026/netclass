# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=731722').fetchone()
d=fitz.open(r['path'])
for i in [30,31,32]:
    t=d[i].get_text()
    lines=[x.strip() for x in t.splitlines() if x.strip()]
    print('='*30,'p%d'% (i+1))
    for ln in lines[:30]: print('  ',ln[:48])
d.close(); con.close()
