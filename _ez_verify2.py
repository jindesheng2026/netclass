# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IMG = re.compile(r'【IMG:([^】]+)】')
ids = [1784192, 1088854, 535611, 1036622, 1043141, 1272548, 535374, 1651546]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in ids:
        r = c.execute('select stem,resource_id from questions where id=?', [qid]).fetchone()
        if not r:
            print(qid, '缺'); continue
        st, rid = r[0], r[1]
        with app.app.test_request_context('/'):
            out = app.render_q(st, rid)
        print('qid=%s rid=%s | %s' % (qid, rid, (st or '').replace('\n', ' ')[:60]))
        print('   styles:', re.findall(r'style="([^"]+)"', out), '| imgs:', IMG.findall(st or ''))
