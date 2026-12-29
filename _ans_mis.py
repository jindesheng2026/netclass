# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 解答题答案却是单个选项字母
    n1=c.execute("select count(*) from questions where pickable=1 and qtype in ('solve','fill') and trim(answer) in ('A','B','C','D')").fetchone()[0]
    # 选择题答案不是 A-D
    n2=c.execute("select count(*) from questions where pickable=1 and qtype='choice' and trim(answer) not in ('A','B','C','D') and answer is not null and answer!=''").fetchone()[0]
    print('解答/填空 答字母:',n1)
    print('选择 答非字母:',n2)
    # 本卷
    rows=c.execute("select id,seq,qtype,answer from questions where resource_id=737041 and pickable=1 and ((qtype in ('solve','fill') and trim(answer) in ('A','B','C','D')))").fetchall()
    print('本卷命中:',[(r[0],r[1],r[2],r[3]) for r in rows])
