# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    al=c.execute("select analysis from questions where id=2185047").fetchone()[0]
    print('LEN',len(al))
    print(al)
