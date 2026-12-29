# -*- coding: utf-8 -*-
import sys, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db, qa
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_optbad_bak'").fetchone()[0]:
        c.execute('create table _optbad_bak as select * from questions where 0')
    rows=[]
    for qid,qt,op,ob,pk,rid,seq,st in c.execute("select id,qtype,options,opts_bad,pickable,resource_id,seq,substr(stem,1,50) from questions where options is not null and options not in ('','[]')"):
        try: o=json.loads(op)
        except: continue
        if not isinstance(o,list): continue
        if any((not ('' if x is None else str(x)).strip()) for x in o): rows.append((qid,qt,ob,pk,rid,seq,o,st))
    print('含空项',len(rows))
    led=[]
    for qid,qt,ob,pk,rid,seq,o,st in rows:
        c.execute('insert into _optbad_bak select * from questions where id=?',[qid])
        c.execute('update questions set opts_bad=1, pickable=0 where id=?',[qid])
        led.append((qid,qt,rid,seq,'原pickable=%d 原opts_bad=%s'%(pk,ob),str(o)[:120]))
    c.commit()
    print('打标并出池',len(led))
    print('池量',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    with open(r'E:\jin\netclass\data\export\选项空项_入库防线_存量_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题号','题型','卷id','卷内序','处置','options'])
        for x in led: w.writerow([x[0],x[1],x[2],x[3],'opts_bad=1 且出池',x[5]])
    print('台账',len(led))
