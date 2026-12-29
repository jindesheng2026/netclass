# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,resource_id,seq from questions where analysis like '%a²+b²＝52%' or analysis like '%a²+b²=52%'").fetchall()
    print('全库 a²+b²=52 命中',len(rows))
    for r in rows: print('  ',r[0],r[1],r[2])
print('ink 033:',app._img_ink('735713','p735713_033.png'))
print('kind 033:',app._img_kind('735713','p735713_033.png'))
print('----------------')
# 修 1753754
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('drop table if exists _gou_bak')
    c.execute('create table _gou_bak as select * from questions where id=1753754')
    a=c.execute('select analysis from questions where id=1753754').fetchone()[0]
    a2=a.replace(u'a²+b²＝52',u'a²+b²＝25').replace(u'a²+b²=52',u'a²+b²=25')
    c.execute('update questions set analysis=? where id=1753754',[a2])
    c.commit()
    print('修复后解析:',repr(c.execute('select analysis from questions where id=1753754').fetchone()[0]))
