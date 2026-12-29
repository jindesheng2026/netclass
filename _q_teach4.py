# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (2186442,2186567,2186585,1650726,1565732,2186398,1891613):
        r=c.execute("select id,resource_id,seq,stem,answer,pickable from questions where id=?",[qid]).fetchone()
        print('=== %d rid%d seq%d pick%d len%d' % (r[0],r[1],r[2],r[5],len(r[3] or '')))
        print((r[3] or ''))
        print('ANS:',repr((r[4] or '')[:60]))
        print()
