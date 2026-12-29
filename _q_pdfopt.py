# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1827032,1834402,1682691,1792008,1812205,2089551,1323438):
        r=c.execute('select id,qtype,stem,options,answer,images from questions where id=?',[qid]).fetchone()
        print('q%d %s'%(r[0],r[1]))
        print('  stem:',(r[2] or '')[:80])
        print('  opts:',repr(r[3])[:120])
        print('  ans :',repr(r[4])[:120])
        print('  imgs:',r[5])
