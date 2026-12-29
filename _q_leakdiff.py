# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
L=re.compile(u'(故选\\s*[：:]\\s*[A-DＡ-Ｄ]|故答案为)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
    h1=[x for x in rows if L.search(x[3] or '')]
    h2=[]
    for x in rows:
        qq={'id':x[0],'resource_id':x[1],'seq':x[2],'qtype':'x','stem':x[3] or '','options':'[]','answer':'','analysis':'','_grade':''}
        if qa.c_ans_leak(qq,{}): h2.append(x[0])
    print('正则命中',len(h1),'Q20命中',len(h2),'差',len(h1)-len(h2))
    for x in h1:
        if x[0] not in h2:
            print('  漏: q%d r%d s%d 字数%d stem=%r'%(x[0],x[1],x[2],len(qa._flat(x[3] or '')),(x[3] or '')[:160].replace('\n','|')))
    print()
    print('=== r31769 池内 24 题逐个看前 80 字 ===')
    r=c.execute("select id,seq,stem from questions where resource_id=31769 and pickable=1 order by seq").fetchall()
    for qid,seq,st in r:
        has='LEAK' if L.search(st or '') else '    '
        print('  [%s] s%d q%d %r'%(has,seq,qid,(st or '')[:80].replace('\n','|')))
