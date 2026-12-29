# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import app, db

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in (2138581, 1607560, 430392):
            r = c.execute('select resource_id,stem from questions where id=?', (qid,)).fetchone()
            h = app.render_q(r[1], r[0], opt=False)
            print('#' + str(qid), 'img=%d table=%d tabletag=%d' % (h.count('<img'), h.count('<table'), h.count('class="q-table"')))
            print('  ', h[:300].replace('\n', ' '))
