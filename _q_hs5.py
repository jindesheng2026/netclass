# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1724827,1724851,1747535,1747559,2118257):
        r=c.execute('select stem,answer,analysis from questions where id=?',[qid]).fetchone()
        print('==',qid); print(r[0]); print('ANS:',repr(r[1]))
        print('ANL:',(r[2] or '')[:260].replace('\n',' / '))
