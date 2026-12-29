# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('sed id seq qtype ans_len anl_len')
    for x in c.execute("select id,seq,qtype,length(answer),length(analysis),answer from questions where resource_id=735892 order by seq").fetchall():
        print('  ',x[0],'s%s'%x[1],x[2],'ans',x[3],'anl',x[4],'|',(x[5] or '')[:40].replace('\n','\\n'))
    print('--- 对比 s3 与 s27 ---')
    for qid in (1762957,1762981):
        r=c.execute('select id,seq,answer,analysis,qtype,options from questions where id=?',[qid]).fetchone()
        print('  ',qid,'s%s'%r[1],r[4],'ans',repr(r[2])[:40],'anl',repr(r[3])[:60])
