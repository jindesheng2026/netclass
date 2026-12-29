# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        r=c.execute("select stem,answer,analysis from questions where id=1679135").fetchone()
        print('STEM:'); print(app.render_q(r[0],733108))
        print('ANL:'); print(app.render_q(r[2],733108))
        rows=c.execute("select id,resource_id,stem,analysis,options from questions where pickable=1 and (stem like '%【IMG:%' or analysis like '%【IMG:%') order by random() limit 400").fetchall()
        hit=0; tot=0
        for qid,rid,st,an,op in rows:
            got=False
            for fld in (st,an,op):
                if not fld or '【IMG:' not in fld: continue
                with app.app.test_request_context('/'):
                    h=app.render_q(fld,rid)
                if 'height:60px;max-height:none' in h: got=True
            if got: hit+=1
            tot+=1
        print('抽样',tot,'命中',hit,'rate ',round(100.0*hit/max(1,tot),1))
