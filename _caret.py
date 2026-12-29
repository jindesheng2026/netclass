# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for pat in ('%^{%','%^2%','%<sup>%'):
        n=c.execute('select count(*) from questions where stem like ?',[pat]).fetchone()[0]
        print(pat,n)
    rows=c.execute("select id,substr(stem,1,80) from questions where stem like '%^{%' limit 5").fetchall()
    for r in rows: print(r[0],repr(r[1]))
