# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=1908646").fetchone()[0]
doc=pymupdf.open(pth)
for i in range(min(4,doc.page_count)):
    t=doc[i].get_text()
    if '1300000' in t or '5G' in t:
        print('='*18,'p%d'%(i+1)); print(t.replace('\n','⏎')); break
doc.close()
print('--- 现库 options ---')
with db.db() as c2:
    c2.execute('PRAGMA busy_timeout=900000')
    print(c2.execute("select options from questions where id=1908646").fetchone()[0])
