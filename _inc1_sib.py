# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,seq,qtype,length(stem),stem,analysis,answer from questions "
                     "where resource_id=737469 order by seq").fetchall()
    print('同卷 %d 题' % len(rows))
    for r in rows:
        print('\n#%s seq%s %s stemlen=%s' % (r[0], r[1], r[2], r[3]))
        print('  stem:', (r[4] or '').replace('\n', ' ⏎ ')[:110])
        print('  anl :', (r[5] or '').replace('\n', ' ⏎ ')[:110])
        print('  ans :', (r[6] or '').replace('\n', ' ⏎ ')[:60])
