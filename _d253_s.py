# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    s=c.execute('select stem from questions where id=1737078').fetchone()[0]
    with app.app.test_request_context('/'):
        h=app.render_q(s,'735391')
    print('1737078 ->',re.findall(r'style="[^"]+"',h))
    # 抽样估影响面
    random.seed(7)
    rows=c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%【IMG%' and (length(stem)-length(replace(stem,'【IMG','')))/4 between 1 and 3").fetchall()
    print('候选总数',len(rows))
    hit=0; samp=0
    for qid,rid,st in random.sample(rows,min(600,len(rows))):
        imgs=app.IMG_RE.findall(st); 
        if len(imgs)>3: continue
        samp+=1
        for f in imgs:
            pW,pH=app._img_px(str(rid),f)
            if pW>=2000 and pH>=1350 and 0.55<=pH/float(pW)<=1.05:
                hit+=1; break
    print('抽样 %d 命中 %d = %.2f%%'%(samp,hit,100.0*hit/max(1,samp)))
