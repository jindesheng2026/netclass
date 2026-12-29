# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
A=re.compile(u'【答案】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    left=[]; n=0
    for qid,ans,anl in c.execute("select id,answer,analysis from questions where pickable=1"):
        if not ans or A.search(ans) is None: continue
        n+=1
        left.append((qid,len(ans),bool((anl or '').strip()),ans[:60]))
    print('answer 仍含【答案】',n,'题')
    from collections import Counter
    print('  analysis 已非空',sum(1 for x in left if x[2]),'| analysis 空',sum(1 for x in left if not x[2]))
    for x in left[:8]: print('  #%d len%d anl=%s | %s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~')))
    print()
    print('=== 渲染复核 #2163442 ===')
    r=c.execute('select answer,analysis,resource_id from questions where id=2163442').fetchone()
    with app.app.test_request_context('/'):
        h=app.render_q(r[0],r[2],opt=False); h2=app.render_q(r[1],r[2],opt=False)
        print(' answer:',r[0],'| 渲染',len(h),'img',h.count('<img'))
        print(' analysis 渲染',len(h2),'img',h2.count('<img'))
    print()
    print('=== 渲染复核 #1262099 ===')
    r=c.execute('select answer,analysis,resource_id from questions where id=1262099').fetchone()
    with app.app.test_request_context('/'):
        h=app.render_q(r[0],r[2],opt=False); h2=app.render_q(r[1],r[2],opt=False)
        print(' answer:',r[0],'| img',h.count('<img'))
        print(' analysis 渲染',len(h2),'img',h2.count('<img'))
