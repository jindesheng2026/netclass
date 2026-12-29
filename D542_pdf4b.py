# -*- coding: utf-8 -*-
import os,sys,sqlite3,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
def scan(rid, kws, label):
    rr=c.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone(); p=rr['path']
    print('#'*70, label, rid, 'exists',os.path.exists(p))
    if not os.path.exists(p): return
    doc=fitz.open(p)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if any(k in t for k in kws):
            print('=== 页',i,'==='); print(t[:1100])
scan(27544,['化简','分式','x+1'],'1498 分式')
scan(737695,['正整数','my','方程组'],'7403 方程组')
scan(737818,['整数位','科学记数法','还原'],'9192 记数法')
c.close()
