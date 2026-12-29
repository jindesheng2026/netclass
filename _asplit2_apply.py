# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
STEMW=re.compile(u'求|解不等式|如图|已知|下列|多少|哪|判断|若|计算|证明|画出|请|填空|选择|回答|_|题答案|A\\.|B\\.|C\\.|D\\.|则|\\|')
QKW=re.compile(u'如图|已知|下列|求证|求')
CUTMK=re.compile(u'【解析】|【详解】|【解答】|【点睛】|【分析】|【小问')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _asplit2_bak as select * from questions where 0')
    c.execute('delete from _asplit2_bak')
    led=[]; skip=[]; shown=0
    for qid,ans,anl,rid,seq in c.execute("select q.id,q.answer,q.analysis,q.resource_id,q.seq from questions q where q.pickable=1"):
        if not ans or u'【答案】' not in ans: continue
        if not anl or len(anl.strip())<20: continue
        a0=ans.find(u'【答案】')
        m=CUTMK.search(ans, a0+4)
        a1=m.start() if m else len(ans)
        new=ans[a0+4:a1].strip()
        front=ans[:a0]
        if len(new)<1: continue
        if a0>0:
            if not STEMW.search(front): skip.append((qid,rid,seq,front[-40:])); continue
            if u'=' in front and u'_' not in front and not QKW.search(front):
                skip.append((qid,rid,seq,front[-40:])); continue
        if shown<8:
            print('#%d rid%d %d->%d 新:%s'%(qid,rid,len(ans),len(new),new[:60].replace(chr(10),'~'))); shown+=1
        c.execute('insert into _asplit2_bak select * from questions where id=?',[qid])
        c.execute('update questions set answer=? where id=?',[new,qid])
        led.append([qid,rid,seq,len(ans),len(new)])
    c.commit()
    print('落库',len(led),'| 跳过',len(skip))
    for x in skip: print('  skip #%d rid%d seq%d %s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~')))
    with open(r'E:\jin\netclass\data\export\答案解析二次切分_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','题序','原长','新长']); wr.writerows(led)
    print('台账已写')
