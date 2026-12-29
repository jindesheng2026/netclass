# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid,kw in [(732377,['三条线段','三角形的是']),(739555,['等式变形错误','等式变形']),
  (741182,['篮球','不等关系']),(743329,['2a+b','定义关于']),(743330,['2a+b','定义关于'])]:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    print('='*70,rid,os.path.exists(r[0]) if r else 'NO',(r[0] if r else '')[-45:])
    if not r: continue
    doc=pymupdf.open(r[0])
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kw):
            for k in kw:
                j=t.find(k)
                if j>=0:
                    print(f'p{i+1}[{k}]',t[max(0,j-50):j+240].replace('\n',' ')); break
    doc.close()
con.close()
