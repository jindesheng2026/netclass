# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import app, db
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
IDS=[1681444,1705074,1704189,1704070,1686832]
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in IDS:
            r=c.execute("""select q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.images,r.name
                           from questions q join resources r on r.id=q.resource_id where q.id=?""",[qid]).fetchone()
            print('='*72)
            print('%d | rid%d | seq%s | %s | %s'%(qid,r[0],r[1],r[2],r[7][:40]))
            st=r[3] or ''
            for fn in app.IMG_RE.findall(st):
                p=os.path.join(r'E:\jin\netclass\data\media',str(r[0]),fn)
                if os.path.exists(p):
                    w,h=Image.open(p).size
                    print('   STEM图 %s %dx%d ratio=%.2f '%(fn,w,h,w/float(h)))
                else: print('   MISS',fn)
            for fn in app.IMG_RE.findall(r[4] or ''):
                p=os.path.join(r'E:\jin\netclass\data\media',str(r[0]),fn)
                if os.path.exists(p):
                    w,h=Image.open(p).size
                    print('   OPT图  %s %dx%d'%(fn,w,h))
            print('   STEM:',st[:300].replace('\n',' / '))
            print('   HTML:',app.render_q(st,r[0])[:600])
