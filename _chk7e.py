# -*- coding: utf-8 -*-
import sys, json, re, html
sys.path.insert(0, r'E:\jin\netclass')
import app, db

sys.path.insert(0, r'E:\jin\netclass')
import _q7e_fix as F  # 复用 NEW 字典（dry，不 apply）

TAG = re.compile(r'<[^>]+>')

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid, d in sorted(F.NEW.items()):
            r = c.execute('select resource_id from questions where id=?', (qid,)).fetchone()
            rid = r[0]
            print('=' * 90)
            print('#' + str(qid))
            for fld in ('stem', 'analysis'):
                if fld in d:
                    h = app.render_q(d[fld], rid, opt=False)
                    t = TAG.sub('', h)
                    t = t.replace('\n', ' ').replace('  ', ' ')
                    print('  %s ->' % fld, t[:420])
            if 'options' in d:
                for i, o in enumerate(d['options']):
                    h = app.render_q(o, rid, opt=True)
                    print('  opt%s ->' % 'ABCD'[i], TAG.sub('', h)[:120])
                    print('       html:', h[:200])
