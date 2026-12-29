# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('--- 741078 卷内 seq 90-110 ---')
    for r in c.execute("select seq,qtype,substr(stem,1,46),answer from questions where resource_id=741078 and seq between 90 and 110 order by seq").fetchall():
        print(' seq%-4s %-6s | %s | %s' % (r[0], r[1], r[2].replace(chr(10), '~'), (r[3] or '')[:20]))
    print()
    print('--- 2257041 全字段 ---')
    r = c.execute("select id,seq,stem,options,answer,analysis,images,pickable from questions where id=2257041").fetchone()
    print(tuple(r))
