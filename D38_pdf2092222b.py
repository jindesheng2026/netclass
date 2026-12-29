# -*- coding: utf-8 -*-
import fitz, os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
p=con.execute('select path from questions q left join resources rs on rs.id=q.resource_id where q.id=2092222').fetchone()['path']; con.close()
print(p)
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '2 个整数解' in t or ('3-2x' in t.replace(' ','') and 'm' in t):
        print('page',i); print(t)
