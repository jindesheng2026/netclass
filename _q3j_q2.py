# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1849691, 2173572, 1849678, 1849685]
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r = c.execute('select id,seq,qtype,stem,options,answer,analysis,images,pickable from questions where id=?', (qid,)).fetchone()
            print('#' + str(qid), 'seq=%d %s pick=%d' % (r[1], r[2], r[8]))
            print('  stem:', (r[3] or '').replace('\n', ' ⏎ ')[:300])
            print('  opts:', (r[4] or '')[:200])
            print('  ans :', (r[5] or '').replace('\n', ' ⏎ ')[:150])
            print('  anl :', (r[6] or '').replace('\n', ' ⏎ ')[:200])
            print('  imgs:', (r[7] or '')[:150])
            print('-' * 90)
