# -*- coding: utf-8 -*-
import fitz, os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
p=con.execute('select path from questions q left join resources rs on rs.id=q.resource_id where q.id=1873941').fetchone()['path']; con.close()
doc=fitz.open(p); print('页数',len(doc),p)
for i,page in enumerate(doc):
    t=page.get_text()
    if 'x' in t and ('36x' in t.replace(' ','') or 'x²' in t or '9)' in t):
        print('='*40,'page',i); print(t[:1100])
