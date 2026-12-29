# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=1889656").fetchone()[0]
print('path:',pth)
doc=pymupdf.open(pth)
hits=[]
for i in range(doc.page_count):
    t=doc[i].get_text()
    for k in [k for k in range(len(t)) if t.startswith('绥化',k)]:
        seg=t[max(0,k-140):k+320].replace('\n','⏎')
        if '计算' in seg: hits.append((i+1,seg))
for i,s in hits: print('=== p%d ==='%i); print(s); print()
doc.close()
