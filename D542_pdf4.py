# -*- coding: utf-8 -*-
import os,sys,sqlite3,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
# 27544 D盘可读性
r=c.execute('SELECT path FROM resources WHERE id=27544').fetchone()
print('27548 path:',r['path'],'| exists:',os.path.exists(r['path']))
for rid,kw in ((737695,('正整数解','±4','4x + y')),(737689,('2025','506','角平分线')),(737818,('整数位','10⁴','科学记数法'))):
    rr=c.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    p=rr['path']; print('='*60,rid,'exists:',os.path.exists(p)); print(p)
    if not os.path.exists(p): continue
    doc=fitz.open(p)
    for i,pg in enumerate(doc):
        t=pg.get_text()
        if all(k in t for k in kw[:2]):
            print(' --- 页',i,'---'); print(t[:900])
c.close()
