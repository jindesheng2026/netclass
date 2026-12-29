# -*- coding: utf-8 -*-
import sys, json, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db
from PIL import Image

IDS = [1285118, 1293412, 1271458]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r = c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,'
                          'r.name,r.subject,r.grade,r.path,r.ext from questions q join resources r on r.id=q.resource_id '
                          'where q.id=?', (qid,)).fetchone()
            if not r:
                print('\n#' + str(qid), '不存在')
                continue
            print('\n' + '=' * 100)
            print('#%d seq=%s %s pick=%s 卷%d' % (r[0], r[2], r[3], r[9], r[1]))
            print('卷名', r[10], '|', r[11], r[12])
            print('路径', r[13])
            print('--- stem ---')
            print((r[4] or '').replace('\n', ' ⏎ ')[:600])
            print('--- options ---')
            print((r[5] or '')[:420])
            print('--- answer ---')
            print((r[6] or '').replace('\n', ' ⏎ ')[:200])
            print('--- analysis ---')
            print((r[7] or '').replace('\n', ' ⏎ ')[:500])
            print('--- images ---')
            print((r[8] or '')[:220])
            for fn in (json.loads(r[8]) if r[8] else []):
                p = os.path.join(r'E:\jin\netclass\data\media', str(r[1]), fn)
                if os.path.isfile(p):
                    print('   %s %s %d KB' % (fn, Image.open(p).size, os.path.getsize(p) // 1024))
                else:
                    print('   %s 文件不存在' % fn)
