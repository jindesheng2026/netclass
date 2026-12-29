# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.name,r.subject,r.grade,r.path,r.question_count,r.parse_msg from questions q join resources r on r.id=q.resource_id where q.id=1762981").fetchone()
    print('rid',r[1],'seq',r[2],'qtype',r[3],'pick',r[8])
    print('卷:',r[9])
    print('subject',r[10],r[11],'| count',r[13])
    print('path',r[12])
    print('msg',r[14])
    print('STEM:',(r[4] or '').replace('\n','\\n')[:600])
    print('OPT :',(r[5] or '')[:200])
    print('ANS :',(r[6] or '')[:200])
    print('ANL :',(r[7] or '').replace('\n','\\n')[:400])
    print('--- 同卷全部题 seq/stem首80 ---')
    for x in c.execute("select id,seq,qtype,length(stem),substr(stem,1,90) from questions where resource_id=? order by seq",[r[1]]).fetchall():
        print('  ',x[0],'s%s'%x[1],x[2],'len',x[3],(x[4] or '').replace('\n','\\n')[:88])
