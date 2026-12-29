# -*- coding: utf-8 -*-
import sys, os, re, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

ids = [2122268, 2103216, 2108527]
with app.app.test_request_context('/'):
    for qid in ids:
        with db.db() as c:
            c.execute('PRAGMA busy_timeout=900000')
            r = c.execute('select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis,q.images '
                          'from questions q where q.id=?', (qid,)).fetchone()
        rid = r[1]
        print('=' * 100)
        print('#' + str(qid), 'rid', rid)
        print('[STEM 渲染]')
        print(app.render_q(r[2], rid, opt=False))
        opts = json.loads(r[3] or '[]')
        print('[OPTIONS]', opts)
        for i, o in enumerate(opts):
            print('  %s: %s' % ('ABCD'[i], app.render_q(o, rid, opt=True)))
        print('[ANSWER]', r[4])
        print('[ANALYSIS 渲染 前400]')
        print(app.render_q(r[5] or '', rid, opt=False)[:400])
        print('[images]', r[6])
        print('[残留 IMG marker]', re.findall(r'【IMG:[^】]*】', (r[2] or '') + (r[3] or '') + (r[5] or '')))
