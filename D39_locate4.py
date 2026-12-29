# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=?',(743247,)).fetchone()
doc=fitz.open(r['path'])
for i,pg in enumerate(doc):
    t=re.sub(r'\s+',' ',pg.get_text())
    if ('m-n' in t or 'm - n' in t) and ('绝对值' in t or 'm+n' in t):
        print('p%d: %s'%(i+1,t[:120]))
doc.close(); con.close()
