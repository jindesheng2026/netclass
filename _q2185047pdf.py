# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=2185047").fetchone()[0]
print('path:',pth)
doc=pymupdf.open(pth)
for i in (145,146,147):
    if i>=doc.page_count: continue
    print('='*18,'p%d 全文'%(i+1))
    print(doc[i].get_text().replace('\n','⏎'))
    print()
doc.close()
