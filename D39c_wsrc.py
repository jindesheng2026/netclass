# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
jobs=[(736172,['属于位似图形的是','位似图形']),(739808,['2(2m','先分解因式']),(739369,['2(2m','先分解因式'])]
for rid,kws in jobs:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print('='*70,rid,os.path.exists(r[0]) if r else 'NO',(r[0] if r else '')[-40:])
    doc=pymupdf.open(r[0])
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kws):
            for k in kws:
                j=t.find(k)
                if j>=0:
                    print(f'p{i+1}[{k}]',t[max(0,j-40):j+220].replace('\n',' ')); break
    doc.close()
con.close()
