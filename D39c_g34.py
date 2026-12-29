# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid,kw in [(737680,['二元一次方程的有','2x-3y']),(737671,['幻方','每行','对角线'])]:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print('='*70,rid,os.path.exists(r[0]),r[0][-45:])
    doc=pymupdf.open(r[0])
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kw):
            for k in kw:
                j=t.find(k)
                if j>=0:
                    print(f'p{i+1}[{k}]',t[max(0,j-50):j+260].replace('\n',' ')); break
    doc.close()
con.close()
