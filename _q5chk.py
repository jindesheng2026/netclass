# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
IDS=[1681444,1705074,1704189,1704070,1686832]
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        print('--- 仍为 fig 的图 ---')
        for qid in IDS:
            r=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
            h=app.render_q(r[1],r[0])
            for mm in re.finditer(r'<img class="q-img fig"[^>]*media/(\d+)/([^"]+)[^>]*style="([^"]*)"',h):
                fn=mm.group(2); p=os.path.join(r'E:\jin\netclass\data\media',str(r[0]),fn)
                wh=''
                if os.path.exists(p): wh='%dx%d'%Image.open(p).size
                print(' %d %s %s  %s'%(qid,fn,wh,mm.group(3)))
        # 抽样：>=7 图题
        rows=c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%【IMG:%' order by random() limit 300").fetchall()
        n7=0; hit=0
        for qid,rid,st in rows:
            if len(app.IMG_RE.findall(st))<=6: continue
            n7+=1
            with app.app.test_request_context('/'):
                h=app.render_q(st,rid)
            if 'max-height:1.6em;max-width' in h: hit+=1
        print('\n抽样>=7图题 %d 条，命中公式档 %d'%(n7,hit))
