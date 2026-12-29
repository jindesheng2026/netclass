# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=1889656").fetchone()[0]
doc=pymupdf.open(pth)
for i in range(doc.page_count):
    t=doc[i].get_text()
    k=t.find('绥化市·中考真题）计算')
    if k<0: continue
    print('=== p%d ==='%(i+1))
    print(t[max(0,k-40):k+520].replace('\n','⏎'))
    print()
doc.close()
