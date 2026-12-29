# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
OUT=[1303915,1303916,1307298,2232384,2232615,2232621,2232639,1318415,1831947,921480,1825281]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_stemlost_out_bak'").fetchone()[0]:
        c.execute('create table _stemlost_out_bak as select * from questions where 0')
    qs=','.join('?'*len(OUT))
    c.execute('insert into _stemlost_out_bak select * from questions where id in (%s)'%qs,OUT)
    n=c.execute('update questions set pickable=0 where id in (%s) and pickable=1'%qs,OUT).rowcount
    c.commit()
    print('出池',n)
    c.execute("update questions set stem=? where id=1295963",[u'解方程组：【IMG:p31481_x7_7_78.png】'])
    c.commit()
    print('1295963 stem:',c.execute('select stem,answer from questions where id=1295963').fetchone()[0])
    print('池量',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
