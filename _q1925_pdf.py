# -*- coding: utf-8 -*-
import sys, pymupdf
sys.path.insert(0,r'E:\jin\netclass')
import db
KEY='还需添加一个条件'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=1925128").fetchone()[0]
print('path:',pth)
doc=pymupdf.open(pth)
print('页数',doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if KEY in t:
        print('='*18,'p%d'%(i+1)); print(t.replace('\n','⏎'))
        break
doc.close()
