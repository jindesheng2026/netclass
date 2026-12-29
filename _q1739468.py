# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path,q.pickable from questions q join resources r on r.id=q.resource_id where q.id=?",[1739468]).fetchone()
    print('q',r[0],'rid',r[1],'s',r[2],r[3],'pk',r[12])
    print('卷',(r[9] or '')[:80],'|',r[10],r[11])
    print('path',r[12])
    print('STEM:',r[4])
    print('OPTS:',r[5])
    print('ANS:',r[6])
    print('ANL:',(r[7] or '')[:600])
    print('IMG:',r[8])
    print()
    print('=== 同卷前后 ===')
    for x in c.execute("select seq,qtype,substr(stem,1,60),substr(answer,1,30),pickable from questions where resource_id=? and seq between ? and ? order by seq",[r[1],max(1,r[2]-2),r[2]+2]).fetchall():
        print(' s%-3d %-6s pk%d %-50s | %s'%(x[0],x[1],x[4],(x[2] or '').replace('\n','⏎')[:50],(x[3] or '').replace('\n','⏎')[:30]))
