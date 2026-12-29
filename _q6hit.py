# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
from PIL import Image
import os
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows=c.execute("select id,resource_id,stem,analysis,options from questions where pickable=1 and (stem like '%【IMG:%' or analysis like '%【IMG:%') order by random() limit 400").fetchall()
        n=0
        for qid,rid,st,an,op in rows:
            for fld in (st,an,op):
                if not fld or '【IMG:' not in fld: continue
                with app.app.test_request_context('/'):
                    h=app.render_q(fld,rid)
                if 'height:60px;max-height:none' not in h: continue
                # 找命中图
                for fn in app.IMG_RE.findall(fld):
                    p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
                    if not os.path.exists(p): continue
                    w,hh=Image.open(p).size
                    if w>=1400 and hh>=450 and w/float(hh)>=2.5:
                        n+=1
                        print('%d|%d  %s  %dx%d  ctx=%s'%(qid,rid,fn,w,hh, fld[max(0,fld.find('【IMG:'+fn)-28):fld.find('【IMG:'+fn)]))
                        break
                if n>=14: break
