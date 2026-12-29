# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
NEW='["13×10⁵","1.3×10⁵","1.3×10⁶","1.3×10⁷"]'
R=re.compile(r'×10\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("update questions set options=? where id=1908646",[NEW])
    c.commit()
    print('1908646 options:',c.execute("select options from questions where id=1908646").fetchone()[0])
    # 统计 ×10+数字 待人工清单
    n=0; sm=[]
    cur=c.execute("""select q.id,q.options,q.answer from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,op,an in rows:
            t=' '.join(x for x in (op,an) if x)
            if t and R.search(t):
                n+=1
                if len(sm)<15: sm.append((qid,t[:80]))
    print('×10+数字(非上标) 题数:',n)
    for q,x in sm: print('  ',q,'|',x)
