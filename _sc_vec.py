# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('本册题数',tuple(c.execute('select count(*) from questions where resource_id=736636').fetchone()))
    print('本册 seq',tuple(c.execute('select min(seq),max(seq) from questions where resource_id=736636').fetchone()))
    rows=c.execute('''select r.id,r.name,r.grade,r.subject,r.stage,r.edition,count(q.id)
        from resources r left join questions q on q.resource_id=r.id
        where r.stage='初中' and (r.name like '%向量%' or r.chapter like '%向量%' or r.unit like '%向量%')
        group by r.id order by 7 desc limit 25''').fetchall()
    print('初中阶段 卷名/章节含「向量」的卷：')
    for x in rows: print(' ',tuple(x))
    n=tuple(c.execute("select count(distinct resource_id),count(*) from resources r where r.stage='初中' and r.name like '%向量%'").fetchone())
    print('卷级合计',n)
    m=tuple(c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and q.stem like '%向量%' and q.pickable=1").fetchone())
    print('初中池内题干含向量的题',m)
    k=tuple(c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and q.stem like '%向量%'").fetchone())
    print('初中题干含向量（含非pickable）',k)
