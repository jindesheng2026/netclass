# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
KW=re.compile(u'(如图|图示|下图|图中|见图|右图|左图|上图)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.images,q.analysis from questions q where q.pickable=1").fetchall()
    A=[];B=[]
    for qid,st,im,al in rows:
        st=st or ''
        if not KW.search(st) or u'【IMG' in st: continue
        im=im or ''
        (A if im not in ('','[]','null') else B).append(qid)
        if im in ('','[]','null') and u'【IMG' not in (al or ''): B.remove(qid)
    ids=A+B
    print('A',len(A),'B',len(B),'合计',len(ids))
    c.execute('drop table if exists _imgmiss_bak2')
    c.execute('create table _imgmiss_bak2 as select * from questions where 0')
    c.execute('insert into _imgmiss_bak2 select * from questions where id in (%s)'%','.join(str(x) for x in ids))
    print('备份',c.execute('select count(*) from _imgmiss_bak2').fetchone()[0])
    c.execute("update questions set pickable=0,txt_bad='题干如图但题干无图引用',txt_reason='题干说「如图/图示/图中」，题干未插【IMG】，前端题干区无图' where id in (%s)"%','.join(str(x) for x in ids))
    c.commit()
    print('出池后 池内',c.execute('select sum(pickable) from questions').fetchone()[0])
