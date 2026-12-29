# -*- coding: utf-8 -*-
import os,sys,sqlite3,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rr=c.execute('SELECT path FROM resources WHERE id=736540').fetchone(); p=rr['path']
print('exists',os.path.exists(p)); print(p)
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if ('HF' in t or 'HF=1' in t or 'AF=CF' in t) or ('CE' in t and 'EF' in t) or ('平行线分线段' in t):
        print('=== 页',i,'==='); print(t[:1200])
c.close()
