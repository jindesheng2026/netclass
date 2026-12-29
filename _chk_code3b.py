# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rem = c.execute("select count(*) from questions where pickable=1 and answer like '#%'").fetchone()[0]
    print('仍以 # 开头的 answer:', rem, '(应为 305)')
    print('\n抽查 6 条剥后：')
    for r in c.execute("select id,resource_id,seq,qtype,answer from questions where id in "
                       "(select id from _qhash_bak) limit 6"):
        print('   #%s seq%s %s %r' % (r[0], r[2], r[3], r[4]))
    print('\n备份行数:', c.execute('select count(*) from _qhash_bak').fetchone()[0])
    print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
