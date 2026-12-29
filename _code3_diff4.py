# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('现表 like #% 且不在备份里的：')
    for r in c.execute("select id,answer from questions where pickable=1 and answer like '#%' "
                       "and id not in (select id from _qhash_bak)"):
        print('   #%s %r' % (r[0], r[1][:30]))
    print('\n备份里剥后的值分布（前 40）：')
    c.execute('select count(*) from _qhash_bak')
