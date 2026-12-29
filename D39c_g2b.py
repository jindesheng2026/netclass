# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (732902,732974):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0]); print('='*70,rid)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if ('不等式组' in t and ('y' in t) and ('个数' in t or '几个' in t or '一元一次' in t)):
            if 'y -4' in t or 'y-4' in t or '两个未知数' in t or '二元' in t:
                print('--- p',i+1)
                print(t[:600].replace('\n',' '))
    doc.close()
con.close()
