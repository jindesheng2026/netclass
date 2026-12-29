# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from docx import Document
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select path from resources where id=735391').fetchone()
print('path=',r[0] if r else None)
p=r[0]
if not os.path.isabs(p): p=os.path.join(r'E:\jin\netclass',p) if not p.startswith('data') else os.path.join(r'E:\jin\netclass',p)
print('exists',os.path.exists(p))
if os.path.exists(p):
    d=Document(p)
    for i,para in enumerate(d.paragraphs):
        t=para.text.strip()
        if '教材呈现' in t or 'AD=BC' in t.replace(' ','') or 'AD＝BC' in t:
            print(i,repr(t[:120]))
