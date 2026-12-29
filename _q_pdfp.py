# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
T={1323438:(19416,'p19416_p7_2.png'),1827032:(730637,'p730637_p3_1.png'),1834402:(730852,'p730852_p10_2.png'),
   1682691:(728958,'p728958_p4_4.png'),1792008:(729305,'p729305_p7_4.png'),1812205:(730081,'p730081_p2_4.png'),
   2089551:(19098,'p19098_p3_1.png')}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,(rid,fn) in T.items():
        pth=c.execute('select path from resources where id=?',[rid]).fetchone()[0]
        m=re.search(r'_p(\d+)_',fn)
        pg=int(m.group(1))-1
        d=pymupdf.open(pth)
        t=d[pg].get_text()
        print('='*20,'q%d rid%d 图%s 第%d页'%(qid,rid,fn,pg+1))
        print(t[:1200])
        print()
