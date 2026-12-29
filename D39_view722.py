# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=731722').fetchone()
d=fitz.open(r['path'])
print('页数',len(d))
for i,p in enumerate(d):
    t=p.get_text()
    lines=[x.strip() for x in t.splitlines() if x.strip()]
    print('--- p%d 行数%d'%(i+1,len(lines)))
    for ln in lines[:18]: print('  ',ln[:50])
    if i>=3: break
d.close(); con.close()
