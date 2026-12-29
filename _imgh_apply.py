# -*- coding: utf-8 -*-
import sys, re, os, csv
sys.path.insert(0,r'E:\jin\netclass')
import img_guard as g, db
csv.field_size_limit(1<<30)
MD=r'E:\jin\netclass\data\media'
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
FLD={'stem':'stem','options':'options','answer':'answer','analysis':'analysis'}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _imghead2_bak as select * from questions where 0')
    c.execute('delete from _imghead2_bak')
    led=[]; shown=0; tot=0
    for qid,rid,st,op,an,anl in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            nv,k=g.close_heads(f, os.path.join(MD,str(rid)))
            if not k: continue
            if shown<6:
                i=f.find(u'【IMG:'); print('#%d %s 补%d'%(qid,lab,k))
                print('   前:',repr(f[max(0,i-10):i+50]))
                print('   后:',repr(nv[max(0,i-10):i+50]))
                shown+=1
            c.execute('insert into _imghead2_bak select * from questions where id=?',[qid])
            c.execute('update questions set %s=? where id=?'%FLD[lab],[nv,qid])
            led.append([qid,rid,FLD[lab],k])
            tot+=k
    c.commit()
    print('落库字段',len(led),'题',len(set(x[0] for x in led)),'处',tot)
    with open(r'E:\jin\netclass\data\export\IMG断头补头_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','字段','补数']); wr.writerows(led)
    # 复核残留
    left=0; lq=set()
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f in (st,op,an,anl):
            if f and u'【IMG:' in f:
                d=f.count(u'【IMG:')-len(OK.findall(f))
                if d>0: left+=d; lq.add(qid)
    print('残留断头',left,'处',len(lq),'题')
