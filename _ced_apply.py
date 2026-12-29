# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
MERGE=re.compile(u'÷\\s?\u00b8')          # ÷¸ 连写先收成一个 ÷
CED=u'\u00b8'
FLD={'stem':'stem','options':'options','answer':'answer','analysis':'analysis'}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _ced_bak as select * from questions where 0')
    c.execute('delete from _ced_bak')
    led=[]; merge=0; ced=0; shown=0
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or CED not in f: continue
            old=f
            m1=len(MERGE.findall(f)); new=MERGE.sub(u'÷',f)
            m2=new.count(CED); new=new.replace(CED,u'÷')
            if new==old:
                continue
            if shown<8:
                i=old.find(CED)
                print('#%d %s  ÷¸收%d  ¸转÷%d'%(qid,lab,m1,m2))
                print('   前:',repr(old[max(0,i-30):i+30].replace('\n','~')))
                print('   后:',repr(new[max(0,i-30):i+30].replace('\n','~')))
                shown+=1
            c.execute('insert into _ced_bak select * from questions where id=?',[qid])
            c.execute('update questions set %s=? where id=?'%FLD[lab],[new,qid])
            led.append([qid,FLD[lab],m1,m2,old.count(CED),new.count(CED)])
            merge+=m1; ced+=m2
    c.commit()
    print('落库字段',len(led),'题',len(set(x[0] for x in led)),'÷¸合并',merge,'处  ¸转÷',ced,'处')
    with open(r'E:\jin\netclass\data\export\cedilla转除号_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','÷¸合并处','¸转÷处','改前¸数','改后¸数']); wr.writerows(led)
    left=0
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f in (st,op,an,anl):
            if f and CED in f: left+=1
    print('残留含¸字段',left)
