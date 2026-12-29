# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (2130766,2213010,2130345,1878737,2255742):
        r=c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where id=?",[qid]).fetchone()
        rid=r[1]
        with app.app.test_request_context('/'):
            hs=str(app.render_q(r[2], rid, opt=False))
            ha=str(app.render_q(r[4] or '', rid, opt=False))
            han=str(app.render_q(r[5] or '', rid, opt=False))
        print('='*90)
        print('#%d 题干渲染:'%r[0]); print(hs[:600])
        print('  答案渲染:', ha[:200])
        print('  解析渲染:', han[:300])
        if r[3] and r[3] not in ('[]',''):
            print('  选项原文:', r[3][:150])
