# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (451478,1907265,2086146,1848391):
        r=c.execute('select stem,answer from questions where id=?',[qid]).fetchone()
        t=tuple(r)
        print('==',qid,'ANS',repr(t[1]))
        print('  ',t[0][:200].replace('\n','⏎'))
