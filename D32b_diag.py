# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT images,resource_id FROM questions WHERE id=1731168").fetchone()
rid=q['resource_id']; imgs=json.loads(q['images'])
with app.app.app_context():
    pass
for im in imgs:
    kind=app._img_kind(rid,im)
    w,h=app._img_px(rid,im)
    wr=app._wmf_size(rid,im)
    ink=app._ink_ratio(rid,im)
    try:
        segs,ink2=app._img_ink(rid,im)
    except Exception as e:
        segs,ink2='?',str(e)
    print('%s kind=%-4s px=%dx%d wmf=%s ink=%.2f segs=%s'%(im,kind,w,h,wr,ink,segs))
db.close()
