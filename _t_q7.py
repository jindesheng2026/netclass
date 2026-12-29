# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IDS = [2152498, 2107975, 2131804, 1865152, 2257041, 2147245, 1784843]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r = c.execute("select id,resource_id,stem,options,answer,analysis from questions where id=?", [qid]).fetchone()
        print('=' * 96)
        print('#%d' % r[0])
        with app.app.test_request_context('/'):
            print('题干:', str(app.render_q(r[2], r[1], opt=False)))
            try:
                opts = json.loads(r[3])
            except Exception:
                opts = []
            if opts:
                print('选项:', ' | '.join('%s.%s' % ('ABCD'[i], str(app.render_q(o, r[1], opt=True))) for i, o in enumerate(opts)))
            print('答案:', r[4])
            print('解析:', str(app.render_q(r[5], r[1], opt=False)))
        print()
