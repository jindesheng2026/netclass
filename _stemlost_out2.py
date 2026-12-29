# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
OUT=[23268,25761,2103321,2153003,2075879,2075838,2121335,2121368,363449,363450,363457,365668,384806,389946,738519]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    qs=','.join('?'*len(OUT))
    c.execute('insert into _stemlost_out_bak select * from questions where id in (%s)'%qs,OUT)
    n=c.execute('update questions set pickable=0 where id in (%s) and pickable=1'%qs,OUT).rowcount
    c.commit()
    print('出池',n)
    print('池量',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('备份表累计',c.execute('select count(*) from _stemlost_out_bak').fetchone()[0])
