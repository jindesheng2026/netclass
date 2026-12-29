# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in (1696740,1706434,1706450,1780250):
            r=c.execute("select resource_id,stem,options,answer from questions where id=?",[qid]).fetchone()
            rid=r[0]
            print('=== %d rid%d' % (qid,rid))
            html=app.render_q(r[1],rid)
            for m in re.finditer(r'<img[^>]*>', html):
                print('   ',m.group(0))
            if r[2] and r[2]!='[]':
                ohtml=app.render_q('<img>',rid,False)
                print('   OPT RAW:',r[2][:120])
            print()
