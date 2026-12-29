# -*- coding: utf-8 -*-
import sys, re, os, json
sys.path.insert(0,r'E:\jin\netclass')
import db, app
from collections import Counter
MD=r'E:\jin\netclass\data\media'
A=re.compile(u'【答案】'); P=re.compile(u'【解析】|【详解】|【解答】')
IMG=re.compile(u'(p\\d+_[0-9A-Za-z_\\-]+\\.(?:png|jpe?g|wmf|emf|gif|bmp))', re.I)
print('=== 渲染 1262099 ===')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    q=c.execute('select stem,options,answer,analysis,resource_id from questions where id=1262099').fetchone()
st,op,an,anl,rid=q
with app.app.test_request_context('/'):
    h=app.render_q(an, rid, opt=False)
    print('answer 渲染长度',len(h),'| 含 img 标签', h.count('<img'))
    h2=app.render_q(anl, rid, opt=False)
    print('analysis 渲染长度',len(h2),'| 含 img 标签', h2.count('<img'))
    for fn in ('p17540_310.wmf','p17540_312.wmf'):
        print('  ',fn,'->',app._img_px(rid,fn))
print()
print('=== 全库 1,745 题评估 ===')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0; emptyA=0; crossA=0; crossP=0; miss=[]; alen=[]
    for qid,ans,anl,rid in c.execute("select id,answer,analysis,resource_id from questions where pickable=1"):
        if not ans: continue
        ma=A.search(ans); mp=P.search(ans)
        if not (ma and mp and ma.start()<mp.start()): continue
        if (anl or '').strip(): continue
        n+=1
        na=ans[ma.end():mp.start()].strip(); np_=ans[mp.start():].strip()
        alen.append(len(na))
        if not na: emptyA+=1
        for fn in IMG.findall(na):
            m=re.match(u'p(\\d+)_',fn)
            if m and m.group(1)!=str(rid): crossA+=1; break
        for fn in IMG.findall(np_):
            m=re.match(u'p(\\d+)_',fn)
            if m and m.group(1)!=str(rid):
                crossP+=1
                d=os.path.join(MD,m.group(1))
                base=os.path.splitext(fn)[0]
                if not any(os.path.exists(os.path.join(d,base+e)) for e in ('.png','.jpeg','.jpg','.wmf','.emf','.gif','.bmp')):
                    miss.append((qid,fn))
                break
    alen.sort()
    print('可拆',n,'| 切后答案为空',emptyA,'| 答案段含跨卷图',crossA,'| 解析段含跨卷图',crossP)
    print('切后答案长度 中位',alen[len(alen)//2] if alen else '-','最短',alen[0] if alen else '-')
    print('解析段跨卷图源文件缺失',len(miss))
    for x in miss[:6]: print('  ',x)
