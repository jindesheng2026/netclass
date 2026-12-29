# -*- coding: utf-8 -*-
import sys, re, json, random
sys.path.insert(0,r'E:\jin\netclass')
import app, db, imgkind
from PIL import Image
import os
random.seed(11)
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows=c.execute("select id,resource_id,stem,images from questions where pickable=1 and images<>'[]' limit 6000").fetchall()
    sample=random.sample(rows,600)
    hit=0; ex=[]
    for q,rid,st,ims in sample:
        if len(app.IMG_RE.findall(st or ''))>3: continue
        html=app.render_q(st or '',rid)
        for m in re.finditer(r'style="height:(\d+)px', html):
            hit+=1
            if len(ex)<8: ex.append((q,rid,m.group(1),st[:50].replace('\n','⏎')))
            break
    print('抽样600题中命中新档(D257):',hit, '比例 %.1f%%' % (100.0*hit/600))
    for e in ex: print('  ',e)
