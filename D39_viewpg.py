# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for rid in [738283,738278]:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r['path'])
    print('='*20,'rid%s 页数%d'%(rid,len(d)))
    for i,p in enumerate(d):
        t=p.get_text(); head=[x.strip() for x in t.splitlines() if x.strip()][:1]
        print(' p%d'%(i+1), head[0][:30] if head else '')
    d.close()
con.close()
