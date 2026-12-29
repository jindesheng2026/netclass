# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cols=[d[1] for d in c.execute('PRAGMA table_info(resources)').fetchall()]
    print('resources 列:',cols)
    r=c.execute('select * from resources where id=17013').fetchone()
    for k,v in zip(cols,tuple(r)):
        if isinstance(v,str) and len(v)>90: v=v[:90]+'…'
        print('  ',k,'=',v)
