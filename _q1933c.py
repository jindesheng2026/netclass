# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for r in c.execute('select id,seq,stem from questions where resource_id=737041 and seq<=7 order by seq').fetchall():
        print('='*60); print(r[0],'seq',r[1]); print(repr(r[2]))
