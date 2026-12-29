# -*- coding: utf-8 -*-
import os,sys,sqlite3,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for rid,kws in ((15748,['△','实数根','x+2']),(736540,['DE∥AC','AF=CF','BF'])):
    rr=c.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone(); p=rr['path']
    print('#'*70,rid,'exists',os.path.exists(p)); print(p)
    if not os.path.exists(p): continue
    doc=fitz.open(p)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if all(k in t for k in kws[:2]):
            print('=== 页',i,'==='); print(t[:1100])
c.close()
