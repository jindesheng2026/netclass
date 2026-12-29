# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid,pno in ((739808,14),(739369,13),(736172,8)):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0]); t=doc[pno].get_text()
    i=t.find('4．先分解因式')
    if i<0: i=t.find('2．下列选项')
    print('='*28,rid,'p',pno+1)
    print(t[i:i+360].replace('\n',' ') if i>=0 else t[:200].replace('\n',' '))
    doc.close()
con.close()
