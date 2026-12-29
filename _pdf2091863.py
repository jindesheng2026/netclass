# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
import pymupdf
with db.db() as c:
    pth=c.execute("select path from resources where id=15134").fetchone()[0]
print('pdf',pth)
d=pymupdf.open(pth)
for i,pg in enumerate(d):
    t=pg.get_text()
    if 'xy2' in t.replace(' ','') or ('x' in t and 'y' in t and '求' in t and '2' in t):
        if re.search(r'x\s*2\s*y|xy\s*2|1\s*1', t.replace(' ','')) or '的值' in t:
            print('=== page', i+1)
            print(t[:1800])
