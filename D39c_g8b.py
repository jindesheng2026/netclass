# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (743329,743330):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0])
    for pno in (18,19):
        if pno>=len(doc): continue
        t=doc[pno].get_text()
        if '⊗' in t or '2a' in t or '3 4' in t or 'x=3' in t:
            i=t.find('22')
            print('='*25,rid,'p',pno+1)
            print(t[max(0,i-30):i+400].replace('\n',' ') if i>=0 else t[:300].replace('\n',' '))
    doc.close()
con.close()
