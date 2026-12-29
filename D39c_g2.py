# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
targets={732020:['x-1','是不等式的有'],732902:['一元一次','不等式组的个数'],
 732974:['x+y=1','属于不等式'],733079:['-3<0','不等式的个数'],738056:['一元一次不等式组的有']}
for rid,kws in targets.items():
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0]); print('='*70); print(rid,'页数',len(doc))
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kws):
            for k in kws:
                j=t.find(k)
                if j>=0:
                    print(f'p{i+1} [{k}]', t[max(0,j-60):j+200].replace('\n',' '))
                    break
    doc.close()
con.close()
