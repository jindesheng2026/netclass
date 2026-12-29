# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
OUT=[(2201135,1964045),(2201136,1964052),(2201138,1964056),(2201139,1964065)]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _dup738430_bak as select * from questions where 0')
    rows=[]
    for b,a in OUT:
        t=tuple(c.execute('select id,resource_id,seq,substr(stem,1,60),pickable,cond_reason from questions where id=?',[b]).fetchone())
        rows.append(t); print('出池',b,'保留',a,'|',t[3][:40])
        c.execute('insert into _dup738430_bak select * from questions where id=?',[b])
        c.execute('update questions set pickable=0, cond_bad=1, cond_reason=? where id=?',['dup_in_volume_738430',b])
    c.commit()
    print('池',tuple(c.execute('select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and coalesce(r.internal_only,0)=0').fetchone()))
    with open(r'E:\jin\netclass\data\export\卷738430重复出池_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['出池题','保留题','seq','题干前60字'])
        for (bid,rid,seq,pre,pk,cr),(a) in zip(rows,[x[1] for x in OUT]):
            wr.writerow([bid,a,seq,pre])
    print('台账已写')
