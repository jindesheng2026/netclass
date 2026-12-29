# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for rid in (1953, 2602, 5207):
    print('=' * 20, rid)
    for q in c.execute("select seq, stem from questions where resource_id=? and pickable=1 limit 3", (rid,)):
        print(' seq%d: %s' % (q[0], (q[1] or '').replace('\n', '⏎')[:200]))
c.close()
