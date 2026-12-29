# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(1403,)).fetchone()
con.close()
doc=pymupdf.open(r[0])
print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '捐款' in t or '追加' in t or '集中趋势' in t:
        print('--- p',i+1)
        idx=t.find('捐款')
        print(t[max(0,idx-120):idx+260].replace('\n',' '))
doc.close()
