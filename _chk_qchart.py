# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

SAMPLE = [235072, 430392, 633318, 1204383, 1607560, 2138581, 1843501]
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in SAMPLE:
            r = c.execute('select id,resource_id,stem from questions where id=?', (qid,)).fetchone()
            if not r:
                print('#' + str(qid), '不在库')
                continue
            h = app.render_q(r[2], r[1], opt=False)
            ok = '<table class="q-table">' in h
            cnt = h.count('<tr>')
            print('#' + str(qid), 'table=%s rows=%d' % (ok, cnt))
        # 全库 diff：确认除 stem 外其他字段未动
        n_bak = c.execute('select count(*) from _qchart_bak').fetchone()[0]
        n_chg = 0
        n_other = 0
        for qid in [x[0] for x in c.execute('select id from _qchart_bak').fetchall()]:
            b = c.execute('select stem,options,answer,analysis,images,qtype,pickable from _qchart_bak where id=?', (qid,)).fetchone()
            a = c.execute('select stem,options,answer,analysis,images,qtype,pickable from questions where id=?', (qid,)).fetchone()
            if b[0] != a[0]:
                n_chg += 1
            if tuple(b[1:]) != tuple(a[1:]):
                n_other += 1
        print('备份 %d 题，stem 变化 %d 题，其他字段变化 %d 题' % (n_bak, n_chg, n_other))
        # 池量
        print('pickable=1:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
