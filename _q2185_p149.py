# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=2185047").fetchone()[0]
doc=pymupdf.open(pth)
print('页数',doc.page_count)
for i in (148,):
    if i<doc.page_count:
        print('='*18,'p%d'%(i+1)); print(doc[i].get_text().replace('\n','⏎'))
doc.close()
print('--- 解析末尾(现库) ---')
with db.db() as c2:
    c2.execute('PRAGMA busy_timeout=900000')
    print(repr(c2.execute("select analysis from questions where id=2185047").fetchone()[0][-90:]))
