# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1289639, 1947828, 1280969, 1960343, 1953040, 1947569, 1943345, 2257977,
       1949044, 1286138, 1948501, 2144907, 2110183, 1875654, 1876816]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r = c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,'
                          'r.name,r.subject,r.grade,r.ext,r.path from questions q join resources r on r.id=q.resource_id '
                          'where q.id=?', (qid,)).fetchone()
            if not r:
                print('#' + str(qid), '不存在')
                continue
            print('\n' + '=' * 100)
            print('#%d  seq=%s  %s  pick=%s' % (r[0], r[2], r[3], r[9]))
            print('卷 %s | %s %s | %s' % (r[10], r[11], r[12], r[13]))
            print('路径', r[14])
            print('--- stem ---')
            print((r[4] or '').replace('\n', ' ⏎ ')[:700])
            print('--- options ---')
            print((r[5] or '')[:500])
            print('--- answer ---')
            print((r[6] or '').replace('\n', ' ⏎ ')[:300])
            print('--- analysis ---')
            print((r[7] or '').replace('\n', ' ⏎ ')[:700])
            print('--- images ---')
            print((r[8] or '')[:200])
