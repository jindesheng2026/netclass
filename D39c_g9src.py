# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (732393,739493):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print('='*70,rid,os.path.exists(r[0]),r[0][-50:])
    doc=pymupdf.open(r[0]); print('页数',len(doc))
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if '无解' in t and '整数' in t and 'a' in t:
            j=t.find('无解')
            print(f'p{i+1}',t[max(0,j-160):j+260].replace('\n',' '))
    doc.close()
con.close()
