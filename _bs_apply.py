# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
GEO=re.compile(u'∵|∴|≌|∽|∥|∠')
BS=re.compile(u'\\\\\\s?(?:∠|[A-Z]{1,3}\\s?=\\s?|=)')
def rep(m): return u'∵'+m.group(0)[1:]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    plan=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or '\\' not in f: continue
            if not (GEO.search(f) and BS.search(f)): continue
            k=len(BS.findall(f))
            plan.append((qid,lab,k,f,BS))
    print('待改题',len(plan))
    c.execute('create table if not exists _bs_bak as select * from questions where 0')
    led=[]; shown=0
    for qid,lab,k,old,_ in plan:
        new=BS.sub(rep,old)
        if shown<10:
            i=old.find('\\')
            print('  #%d %s x%d'%(qid,lab,k))
            print('    前:',old[max(0,i-25):i+45].replace('\n','⏎'))
            print('    后:',new[max(0,i-25):i+45].replace('\n','⏎'))
            shown+=1
        c.execute('insert into _bs_bak select * from questions where id=?',[qid])
        c.execute('update questions set %s=? where id=?'%lab,[new,qid])
        led.append([qid,lab,k,old.count('\\'),new.count('\\')])
    c.commit()
    print('落库题数',len(set(x[0] for x in led)),'处数',sum(x[2] for x in led))
    with open(r'E:\jin\netclass\data\export\反斜杠转∵_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','替换处数','改前反斜杠数','改后反斜杠数']); wr.writerows(led)
