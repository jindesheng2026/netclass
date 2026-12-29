# -*- coding: utf-8 -*-
import sys, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
rows=json.load(open(r'E:\jin\netclass\_teach5.json',encoding='utf-8'))
ids=set(r[0] for r in rows)
# 737041 剩余伪题兜底
ids |= {1933779,2194095}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n0=c.execute('select sum(pickable) from questions').fetchone()[0]
    c.execute('drop table if exists _teach2_out_bak')
    c.execute('create table _teach2_out_bak as select * from questions where 0')
    c.execute('create temp table _t2(qid integer primary key)')
    c.executemany('insert into temp._t2 values(?)',[(i,) for i in ids])
    c.execute('insert into _teach2_out_bak select q.* from questions q join temp._t2 t on t.qid=q.id')
    c.execute('update questions set pickable=0 where id in (select qid from temp._t2)')
    c.commit()
    n1=c.execute('select sum(pickable) from questions').fetchone()[0]
    print('本次出池 %d，池内 %d -> %d'%(len(ids),n0,n1))
    print('备份',c.execute('select count(*) from _teach2_out_bak').fetchone()[0])
    # 追加台账
    out=r'E:\jin\netclass\data\export\讲义伪题_出池清单_20261213.csv'
    with open(out,'a',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        for qid in sorted(ids):
            q=c.execute('select q.resource_id,q.seq,q.stem,q.answer,r.name,q.sub from questions q join resources r on r.id=q.resource_id where q.id=?',[qid]).fetchone()
            w.writerow([qid,q[0],q[1],'v5',q[4],q[5],(q[2] or '').replace('\n',' ')[:80],(q[3] or '')[:40]])
    print('台账已追加')
