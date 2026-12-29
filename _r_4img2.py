# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in (1696740,1706434,1706450,1780250):
            r=c.execute("select resource_id,stem,options from questions where id=?",[qid]).fetchone()
            print('=== %d rid%d' % (qid,r[0]))
            for m in re.finditer(r'<img[^>]*>', app.render_q(r[1],r[0])):
                print('   ',m.group(0))
            if r[2] and r[2]!='[]':
                import json
                for o in json.loads(r[2]):
                    for m in re.finditer(r'<img[^>]*>', app.render_q(o,r[0],True)):
                        print('   OPT>',m.group(0))
            print()
