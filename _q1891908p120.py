# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=1891908").fetchone()[0]
doc=pymupdf.open(pth)
print('='*18,'p120'); print(doc[119].get_text().replace('\n','⏎'))
doc.close()
