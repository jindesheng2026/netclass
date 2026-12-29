# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path,q.pickable,q.txt_bad,q.txt_reason,q.cond_bad,q.cond_reason from questions q join resources r on r.id=q.resource_id where q.id=?",[1252414]).fetchone()
    print('q',r[0],'rid',r[1],'s',r[2],r[3],'pk',r[12],'txt_bad',r[13],r[14],'cond_bad',r[15],r[16])
    print('卷',(r[9] or '')[:80],'|',r[10],r[11])
    print('path',r[12])
    print('STEM >>>',repr(r[4]))
    print('OPTS >>>',r[5])
    print('ANS >>>',r[6])
    print('ANL >>>',(r[7] or '')[:400])
    print('IMG >>>',r[8])
    print()
    print('=== 同卷 s1-8 ===')
    for x in c.execute("select seq,qtype,substr(stem,1,70),substr(answer,1,30),length(stem),pickable from questions where resource_id=? order by seq limit 8",[r[1]]).fetchall():
        print(' s%-3d %-6s len%-4d pk%d %-58s | %s'%(x[0],x[1],x[4],x[5],(x[2] or '').replace('\n','⏎')[:58],(x[3] or '').replace('\n','⏎')[:28]))
