# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(737671,)).fetchone()
doc=pymupdf.open(r[0])
for pno in (24,25):
    t=doc[pno].get_text()
    i=t.find('17．')
    if i<0: i=t.find('17.')
    print('='*30,'p',pno+1)
    print(t[i:i+500].replace('\n',' ') if i>=0 else 'no 17')
doc.close(); con.close()
