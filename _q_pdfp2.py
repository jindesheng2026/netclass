# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
T=[(730637,2,'q1827032 第2页末'),(730852,9,'q1834402 第9页末'),(728958,3,'q1682691 第3页末')]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for rid,pg,lab in T:
        pth=c.execute('select path from resources where id=?',[rid]).fetchone()[0]
        d=pymupdf.open(pth)
        t=d[pg-1].get_text()
        print('='*18,lab)
        print(t[-900:])
        print()
