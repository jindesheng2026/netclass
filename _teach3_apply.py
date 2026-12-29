# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
OUT=[928512,928514,928577,928605,928607,928634,928705,928707,928773,928794,928896,928922,
     928955,928962,929034,929055,929064,929089,929094,929096,1299028,1299557,1301288,1301292,
     1301519,1301522,1302822,1306558,1307144,1307604,2096625,1056530,2186586]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _teach3_bak as select * from questions where 0')
    c.execute('delete from _teach3_bak')
    c.execute('insert into _teach3_bak select * from questions where id in (%s)' % ','.join(str(x) for x in OUT))
    print('备份',c.execute('select count(*) from _teach3_bak').fetchone()[0])
    c.execute("update questions set pickable=0, cond_reason='讲义伪题-知识点/方法段' where id in (%s)" % ','.join(str(x) for x in OUT))
    c.commit()
    print('池内',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
