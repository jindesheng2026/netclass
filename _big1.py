# -*- coding: utf-8 -*-
import sys, json, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db
from PIL import Image

QIDS = [1294143]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in QIDS:
            r = c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,'
                          'r.name,r.subject,r.grade,r.path,r.ext,r.internal_only '
                          'from questions q join resources r on r.id=q.resource_id where q.id=?', (qid,)).fetchone()
            print('=' * 100)
            print('#%s seq=%s %s pick=%s rid=%s' % (r[0], r[2], r[3], r[9], r[1]))
            print('卷名', r[10], '|', r[11], r[12], '| ext', r[13], '| internal', r[14])
            print('路径', r[12 + 2 - 1] if False else r[11 + 2])
            print('--- stem ---')
            print(r[4])
            print('--- options ---')
            print(r[5])
            print('--- answer ---')
            print(r[6])
            print('--- analysis ---')
            print((r[7] or '')[:400])
            print('--- images ---')
            print(r[8])
            fns = json.loads(r[8] or '[]')
            for fn in fns:
                p = os.path.join(r'E:\jin\netclass\data\media', str(r[1]), fn)
                if os.path.isfile(p):
                    print('   %-28s %-12s %d KB  wmf=%s' % (fn, Image.open(p).size, os.path.getsize(p) // 1024, app._wmf_size(r[1], fn)))
                else:
                    print('   %-28s 文件不存在' % fn)
            print('\n--- 渲染 stem ---')
            print(str(app.render_q(r[4] or '', r[1], opt=False)))
            if r[5] and r[5] != '[]':
                print('\n--- 渲染 options ---')
                for i, o in enumerate(json.loads(r[5])):
                    print('  %s．%s' % ('ABCD'[i], str(app.render_q(o, r[1], opt=True))))
