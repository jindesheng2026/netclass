# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, docx
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pth=c.execute('select path from resources where id=735911').fetchone()[0]
print('docx',pth)
d=docx.Document(pth)
ps=[p.text for p in d.paragraphs if p.text.strip()]
for i,t in enumerate(ps):
    if '同向而行' in t or '乙先走' in t:
        print('--- para',i)
        for j in range(max(0,i-2),min(len(ps),i+4)):
            print('  |',ps[j][:230])
