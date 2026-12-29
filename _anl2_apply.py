# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
CLOSE=re.compile(u'故选|故答案为|故填|答案[为是][：:]?')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _anl2_bak as select * from questions where 0')
    c.execute('delete from _anl2_bak')
    led=[]; shown=0
    for qid,anl,rid,seq in c.execute("select q.id,q.analysis,q.resource_id,q.seq from questions q where q.pickable=1"):
        if not anl: continue
        cut=None; kind=None
        for k in ('分析','解答','解析','详解'):
            tag=u'【%s】'%k
            if anl.count(tag)<2: continue
            pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
            if CLOSE.search(anl[max(0,pos[1]-30):pos[1]]):
                cut=pos[1]; kind=k
            break
        if not cut: continue
        new=anl[:cut].strip()
        if len(new)<20: continue
        if shown<5:
            print('#%d rid%d seq%d %s 截掉%d字'%(qid,rid,seq,kind,len(anl)-len(new)))
            print('   保留末40:',new[-40:].replace(chr(10),'~'))
            print('   丢弃头40:',anl[cut:cut+40].replace(chr(10),'~'))
            shown+=1
        c.execute('insert into _anl2_bak select * from questions where id=?',[qid])
        c.execute('update questions set analysis=? where id=?',[new,qid])
        led.append([qid,rid,seq,kind,len(anl),len(new)])
    c.commit()
    print('落库',len(led),'题')
    with open(r'E:\jin\netclass\data\export\解析吞下一题_截断_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','题序','标记','原长','新长']); wr.writerows(led)
    print('台账已写')
