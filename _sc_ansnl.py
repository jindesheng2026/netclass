# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,answer,analysis from questions where pickable=1 and answer like '%'||char(10)||'%'").fetchall()
    print('答案含换行',len(rows))
    num=[r for r in rows if all(re.fullmatch(u'[0-9A-Za-z．\.\\-﹣/√]+',x.strip()) for x in r[1].split('\n') if x.strip())]
    print('全数字/字母段',len(num))
    for q in num[:10]:
        print(q[0],'|',q[1].replace('\n','⏎'))
    # 解析尾部重复
    dup=[]
    for qid,an,anl in c.execute("select id,answer,analysis from questions where pickable=1 and analysis like '%'||char(10)||'%'").fetchall():
        ls=[x.strip() for x in (anl or '').split('\n') if x.strip()]
        if len(ls)>=2 and ls[-1]==ls[-2]: dup.append(qid)
    print('解析尾两行重复',len(dup), dup[:8])
