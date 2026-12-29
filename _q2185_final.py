# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    s=c.execute("select stem from questions where id=2185047").fetchone()[0]
    print('池量',n)
    print('stem 尾段:'); print(s[s.index('(3)【应用】'):])
