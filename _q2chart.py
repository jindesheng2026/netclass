# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [2138581, 1843501]
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r = c.execute('''select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,
                                    q.analysis,q.images,r.name,r.ext,r.path,r.subject,r.grade
                             from questions q join resources r on r.id=q.resource_id where q.id=?''', (qid,)).fetchone()
            q = tuple(r)
            print('=' * 110)
            print('#%d rid %d seq %d %s | %s | %s %s | %s' % (q[0], q[1], q[2], q[3], q[9], q[12], q[13], q[10]))
            print('path:', q[11])
            print('[STEM %d] %s' % (len(q[4] or ''), q[4]))
            print('[OPTIONS]', q[5])
            print('[ANSWER]', q[6])
            print('[ANALYSIS %d] %s' % (len(q[7] or ''), q[7]))
            print('[IMAGES]', q[8])
            print('--- 题干渲染 ---')
            print(app.render_q(q[4] or '', q[1], opt=False))
            opts = json.loads(q[5] or '[]')
            if opts:
                print('--- 选项渲染 ---')
                for i, o in enumerate(opts):
                    print(' %s: %s' % ('ABCD'[i], app.render_q(o, q[1], opt=True)))
            imgs = json.loads(q[8] or '[]')
            print('--- 图诊断 ---')
            for fn in imgs:
                try:
                    px = app._img_px(q[1], fn)
                    sz = app._img_size(q[1], fn)
                    ink = app._img_ink(q[1], fn)
                    kd = app._img_kind(q[1], fn)
                    ex = os.path.exists(os.path.join(r'E:\jin\netclass\data\media', str(q[1]), fn))
                    print('  %-28s px=%s size=%s ink=(%s,%.3f) kind=%s exists=%s' % (fn, px, sz, ink[0], ink[1], kd, ex))
                except Exception as e:
                    print('  %-28s ERROR %r' % (fn, e))
