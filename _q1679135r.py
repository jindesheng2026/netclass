# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
from PIL import Image
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for fn in ['p733108_099.png','p733108_590.png','p733108_591.png','p733108_592.png','p733108_593.png']:
            p=os.path.join(r'E:\jin\netclass\data\media\733108',fn)
            w,h=Image.open(p).size
            print(fn, w, h, 'ink=%.2f' % app._ink_ratio(733108,fn))
        r=c.execute("select stem,answer,analysis from questions where id=1679135").fetchone()
        print()
        print('STEM html:'); print(app.render_q(r[0],733108))
        print('ANS html:'); print(app.render_q(r[1],733108))
        print('ANL html:'); print(app.render_q(r[2],733108))
