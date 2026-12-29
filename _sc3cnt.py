# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    total = c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    print('pickable=1:', total)
    for col in ('stem', 'options', 'analysis'):
        n = c.execute("select count(*) from questions where pickable=1 and %s like '%%【IMG:%%'" % col).fetchone()[0]
        print('  %s 含 IMG: %d' % (col, n))
    n_any = c.execute("select count(*) from questions where pickable=1 and (stem like '%【IMG:%' or options like '%【IMG:%' or analysis like '%【IMG:%')").fetchone()[0]
    print('任意字段含 IMG:', n_any)
