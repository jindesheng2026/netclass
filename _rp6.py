# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for rid in (734937,733108,15134,737600,737469,26658):
        r=c.execute("select id,path,name from resources where id=?",[rid]).fetchone()
        print(rid,'|',r[1])
