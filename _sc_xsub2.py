# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
VARS='xya bmnkpqrstuvw'.replace(' ','')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for v in 'xyabmnk':
        for k in '12':
            q="select count(*) from questions where pickable=1 and (options like '%%%s%s＝%%' or options like '%%%s%s=%%')"%(v,k,v,k)
            n=c.execute(q).fetchone()[0]
            print('%s%s=%d '%(v,k,n), end='')
    print()
    rows=c.execute("select id,options from questions where pickable=1 and (options like '%x1＝%' or options like '%x2＝%') limit 16").fetchall()
    for r in rows: print(' -',r[0],r[1][:130])
    print('--- 题干含 x1= ---')
    n=c.execute("select count(*) from questions where pickable=1 and (stem like '%x1＝%' or stem like '%x2＝%' or stem like '%x1=%' or stem like '%x2=%')").fetchone()[0]
    print('stem命中',n)
    rows=c.execute("select id,stem from questions where pickable=1 and (stem like '%x1＝%' or stem like '%x1=%') limit 6").fetchall()
    for r in rows: print(' *',r[0],r[1][:120].replace('\n','/'))
