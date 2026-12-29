# -*- coding: utf-8 -*-
import os,sys,sqlite3,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rr=c.execute('SELECT path FROM resources WHERE id=734737').fetchone(); p=rr['path']
print('exists',os.path.exists(p)); print(p)
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if ('垂直平分线' in t or 'ACDE' in t or '四边形 ACDE' in t) and ('DF' in t):
        print('=== 页',i,'==='); print(t[:900])
c.close()
