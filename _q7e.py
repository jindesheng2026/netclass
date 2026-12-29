# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [2147018, 2123908, 2127613, 2138433, 2127308, 2257184, 1274362]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r = c.execute('''select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
                    q.images,q.pickable,q.has_answer,r.name,r.subject,r.grade,r.ext,r.path,r.stage
                    from questions q join resources r on r.id=q.resource_id where q.id=?''', (qid,)).fetchone()
            if not r:
                print('#%d 不在库' % qid, '\n' + '=' * 100)
                continue
            print('#%d  rid=%d seq=%d %s pick=%d hasans=%d' % (r[0], r[1], r[2], r[3], r[9], r[10]))
            print('  卷: %s | %s %s %s | %s' % (r[11], r[12], r[13], r[14], r[16]))
            print('  path:', r[15])
            print('  stem:', (r[4] or '').replace('\n', ' ⏎ ')[:600])
            print('  opts:', (r[5] or '')[:300])
            print('  ans :', (r[6] or '').replace('\n', ' ⏎ ')[:300])
            print('  anl :', (r[7] or '').replace('\n', ' ⏎ ')[:600])
            print('  imgs:', (r[8] or '')[:300])
            print('=' * 100)
