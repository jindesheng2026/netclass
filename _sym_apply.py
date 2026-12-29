# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
ids=[int(r['qid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\符号字体损坏_出池清单_20261213.csv','r',encoding='utf-8-sig'))]
print('清单',len(ids))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ex=c.execute("select count(*) from sqlite_master where type='table' and name='_sym_out_bak'").fetchone()[0]
    if not ex:
        c.execute('create table _sym_out_bak as select * from questions where 0')
        print('建备份表')
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    n=0
    for i in ids:
        row=c.execute("select q.id,q.resource_id,q.seq,q.pickable from questions q where q.id=? and q.pickable=1",[i]).fetchone()
        if not row: print('  跳过(非池内)',i); continue
        c.execute('insert into _sym_out_bak select * from questions where id=?',[i])
        c.execute('update questions set pickable=0 where id=?',[i])
        n+=1
    c.commit()
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    bak=c.execute('select count(*) from _sym_out_bak').fetchone()[0]
    print('出池 %d | 池 %d -> %d | 备份 %d'%(n,before,after,bak))
