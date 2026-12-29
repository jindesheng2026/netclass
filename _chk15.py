# -*- coding: utf-8 -*-
"""15 题落库核对 + 渲染检查"""
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1289639, 1947828, 1280969, 1960343, 1953040, 1947569, 1943345, 2257977,
       1949044, 1286138, 1948501, 2144907, 2110183, 1875654, 1876816]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        print('备份 _q15_bak', c.execute('select count(*) from _q15_bak').fetchone()[0])
        cols = [d[0] for d in c.execute('select * from _q15_bak limit 0').description]
        bak = c.execute('select * from _q15_bak').fetchall()
        diff = {}
        for b in bak:
            r = c.execute('select * from questions where id=?', (b[cols.index('id')],)).fetchone()
            for k in ('stem', 'options', 'answer', 'analysis', 'images', 'qtype', 'pickable'):
                if k in cols and (b[cols.index(k)] or '') != (r[cols.index(k)] or ''):
                    diff[k] = diff.get(k, 0) + 1
        print('diff', diff)

        for qid in IDS:
            r = c.execute('select id,seq,qtype,stem,options,answer,analysis,images,pickable from questions where id=?', (qid,)).fetchone()
            print('\n' + '=' * 96)
            print('#%d seq=%s %s pick=%d' % (r[0], r[1], r[2], r[8]))
            print(' stem →', (r[3] or '').replace('\n', ' ⏎ ')[:180])
            print(' html →', str(app.render_q(r[3] or '', r[0], opt=False))[:300])
            if r[4] and r[4] != '[]':
                print(' opts →', r[4][:180])
            print(' ans  →', (r[5] or '')[:80])
            print(' anl  →', (r[6] or '').replace('\n', ' ⏎ ')[:150])
        print('\n池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
