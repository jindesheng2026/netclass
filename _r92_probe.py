# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
sys.path.insert(0, r"E:\jin\netclass")
import config
DB=os.path.join(config.BASE_DIR if hasattr(config,"BASE_DIR") else r"E:\jin\netclass\data", "app.db")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row

def media(rid, fn):
    return os.path.join(config.MEDIA_DIR, str(rid), fn)

for qid in (1696740,1706434,1706450,1288704):
    r=c.execute("select id,resource_id,stem,images from questions where id=?",(qid,)).fetchone()
    if not r: print(qid,"MISSING"); continue
    rid=r["resource_id"]; imgs=json.loads(r["images"] or "[]")
    print("="*70); print(qid,"rid",rid,"n_img",len(imgs))
    print("stem:",(r["stem"] or "")[:80])
    import app
    for fn in imgs:
        p=media(rid, app._media_name(fn))
        px=app._img_px(rid,fn); wmf=app._wmf_size(rid,fn); ink=app._img_ink(rid,fn)
        print(" ",fn,"px=%s"%(px,),"wmf=%s"%(wmf,),"ink(segs,ratio)=%s"%(ink,),
              "exists",os.path.exists(p))
