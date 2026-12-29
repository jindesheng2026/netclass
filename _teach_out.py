# -*- coding: utf-8 -*-
import sys, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
rows=json.load(open(r'E:\jin\netclass\_teach4.json',encoding='utf-8'))
ids=[r[0] for r in rows]
extra=[1933783,2194097]
ids=list(set(ids+extra))
print('待出池',len(ids))
print('737041 命中:',sorted([r for r in rows if r[1]==737041], key=lambda x:x[2]))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('drop table if exists _teach_out_bak')
    c.executescript('''
      create table _teach_out_bak as select * from questions where 0;
    ''')
    c.execute("insert into _teach_out_bak select * from questions where pickable=1")
    # 删除多余的：重建精确备份
    c.execute('delete from _teach_out_bak')
    c.execute("attach database ':memory:' as m")
    n0=c.execute('select sum(pickable) from questions').fetchone()[0]
    c.execute('create temp table _tid(qid integer primary key)')
    c.executemany('insert into temp._tid values(?)',[(i,) for i in ids])
    c.execute('insert into _teach_out_bak select q.* from questions q join temp._tid t on t.qid=q.id')
    c.execute('update questions set pickable=0 where id in (select qid from temp._tid)')
    c.commit()
    n1=c.execute('select sum(pickable) from questions').fetchone()[0]
    print('池内 %d -> %d （- %d）'%(n0,n1,n0-n1))
    print('备份行数',c.execute('select count(*) from _teach_out_bak').fetchone()[0])
    # 台账
    out=r'E:\jin\netclass\data\export\讲义伪题_出池清单_20261213.csv'
    with open(out,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','类型','卷名','subject','题干前80字','答案前40字'])
        for qid,rid,seq,k in [(r[0],r[1],r[2],r[3]) for r in rows]+[(1933783,737041,7,'B'),(2194097,737041,7,'B')]:
            q=c.execute('select q.stem,q.answer,r.name,r.subject from questions q join resources r on r.id=q.resource_id where q.id=?',[qid]).fetchone()
            st=(q[0] or '').replace('\n',' ')
            w.writerow([qid,rid,seq,k,q[2],q[3],st[:80],(q[1] or '')[:40]])
    print('台账',out)
