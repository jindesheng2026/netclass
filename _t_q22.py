# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
print('单测:')
print(' 断头:', qa.c_img_head({'stem':u'如图【IMG:p59520_344. 10分'}, {}))
print(' 完整:', qa.c_img_head({'stem':u'如图【IMG:p59520_344.png】'}, {}))
print(' 选项断头:', qa.c_img_head({'stem':'x','options':u'["【IMG:p1_2. ","b"]'}, {}))
print()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hit=0; tot=0
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        tot+=1
        q={'stem':st,'options':op,'answer':an,'analysis':anl}
        d=qa.c_img_head(q,{})
        if d: hit+=1
    print('全库 %d 题，Q22 命中 %d 题'%(tot,hit))
