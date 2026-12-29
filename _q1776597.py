# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    q=tuple(c.execute('''select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,q.kp
        ,r.name,r.path,r.grade,r.subject,r.stage,r.category,r.edition,r.unit,r.year,r.is_exam,r.parse_status
        from questions q join resources r on r.id=q.resource_id where q.id=?''',[1776597]).fetchone())
    cols='id resource seq qtype stem options answer analysis pickable kp name path grade subject stage category edition unit year is_exam parse_status'.split()
    for k,v in zip(cols,q): print('【%s】%s'%(k,v))
    print('-'*60)
    st=r=c.execute('select stage,count(*) from resources group by stage').fetchall()
    for x in st: print('stage',tuple(x))
    g=c.execute('select grade,count(*) from resources group by grade order by 2 desc').fetchall()
    print('grade top20:')
    for x in g[:20]: print(' ',tuple(x))
