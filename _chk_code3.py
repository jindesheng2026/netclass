# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1285118, 1293412, 1271458]
FIELDS = ['stem', 'options', 'answer', 'analysis', 'images', 'qtype', 'pickable']

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        print('== 落库 diff ==')
        for qid in IDS:
            now = c.execute('select ' + ','.join(FIELDS) + ' from questions where id=?', (qid,)).fetchone()
            old = c.execute('select ' + ','.join(FIELDS) + ' from _qimg3_bak where id=?', (qid,)).fetchone()
            diff = [f for i, f in enumerate(FIELDS) if (now[i] or '') != (old[i] or '')]
            print('#%d 变化字段 %s' % (qid, ','.join(diff) or '无'))
        print('\n== 渲染核对 ==')
        for qid in IDS:
            r = c.execute('select id,resource_id,seq,qtype,stem,options,answer,analysis,q.pickable from questions q where id=?', (qid,)).fetchone()
            rid = r[1]
            stem_html = app.render_q(r[4] or '', rid, opt=False)
            opt_html = ''
            try:
                opts = json.loads(r[5] or '[]')
            except Exception:
                opts = []
            for i, o in enumerate(opts):
                opt_html += app.render_q(o, rid, opt=True) + ' | '
            print('\n#%d seq%s %s' % (qid, r[2], r[3]))
            print('  stem:', str(stem_html)[:300].replace('\n', ' '))
            if opt_html:
                print('  opts:', str(opt_html)[:260])
            print('  ans :', (r[6] or '')[:80])
            print('  anl :', str(app.render_q(r[7] or '', rid))[:160].replace('\n', ' '))
        print('\n== 池量 ==')
        print('pickable=1:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
