# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
GEO=re.compile(u'∵|∴|≌|∽|∥|∠')
BS=re.compile(u'\\\\\\s?(?:∠|[A-Z]{1,3}\\s?=\\s?|=)')
def rep(m): return u'∵'+m.group(0)[1:]
FLD={'stem':'stem','anl':'analysis'}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('delete from _bs_bak')
    plan=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or '\\' not in f: continue
            if not (GEO.search(f) and BS.search(f)): continue
            plan.append((qid,lab,BS.findall(f),f))
    print('待改字段',len(plan),'题',len(set(x[0] for x in plan)))
    led=[]; shown=0
    for qid,lab,mm,old in plan:
        new=BS.sub(rep,old)
        if shown<8:
            i=old.find('\\')
            print('  #%d %s x%d'%(qid,lab,len(mm)))
            print('    前:',old[max(0,i-22):i+40].replace('\n','⏎'))
            print('    后:',new[max(0,i-22):i+40].replace('\n','⏎'))
            shown+=1
        c.execute('insert into _bs_bak select * from questions where id=?',[qid])
        c.execute('update questions set %s=? where id=?'%FLD[lab],[new,qid])
        led.append([qid,FLD[lab],len(mm),old.count('\\'),new.count('\\')])
    c.commit()
    print('落库字段',len(led),'题',len(set(x[0] for x in led)),'替换处数',sum(x[2] for x in led))
    with open(r'E:\jin\netclass\data\export\反斜杠转∵_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','字段','替换处数','改前反斜杠数','改后反斜杠数']); wr.writerows(led)
    print('台账已写')
