# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('--- 含 鈭/鈻 的卷 ---')
    for rid,cnt,pk,name in c.execute("""
      select r.id, count(*), sum(q.pickable), r.name from questions q join resources r on r.id=q.resource_id
      where r.id in (select distinct resource_id from questions where stem like '%鈭%' or analysis like '%鈭%' or answer like '%鈭%' or stem like '%鈻%' or analysis like '%鈻%')
      group by r.id""").fetchall():
        tot=c.execute('select count(*), sum(pickable) from questions where resource_id=?',[rid]).fetchone()
        print('rid=%s 卷内题 %s 池内 %s | %s'%(rid,tot[0],tot[1],name))
    print('--- 掳（度数符号丢失）---')
    n=c.execute("select count(*) from questions where pickable=1 and (stem like '%掳%' or analysis like '%掳%' or answer like '%掳%')").fetchone()[0]
    nr=c.execute("select count(distinct resource_id) from questions where pickable=1 and (stem like '%掳%' or analysis like '%掳%' or answer like '%掳%')").fetchone()[0]
    print('池内题',n,'卷',nr)
    print('--- 伪 / 垹 / 柍 ---')
    for ch in (u'伪',u'垹',u'柍',u'锛'):
        m=c.execute("select count(*) from questions where pickable=1 and (stem like ? or analysis like ? or answer like ?)",['%'+ch+'%']*3).fetchone()[0]
        print(ch,m)
