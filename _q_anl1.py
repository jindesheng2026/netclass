# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis,pickable from questions where pickable=1").fetchall()
    hit=[]
    for qid,rid,seq,st,al,pk in rows:
        qq={'id':qid,'resource_id':rid,'seq':seq,'qtype':'x','stem':st or '','options':'[]','answer':'','analysis':al or '','_grade':'','_subject':''}
        r=qa.c_anl_swallow(qq,{})
        if r: hit.append((qid,rid,seq,r,al or ''))
    print('命中',len(hit))
    for qid,rid,seq,r,al in hit:
        print('  q%d r%d s%d %s'%(qid,rid,seq,r))
        print('   anl=',al[:260].replace('\n','|'))
        nm=c.execute("select name from resources where id=?",[rid]).fetchone()
        print('   卷=',nm[0] if nm else '')
