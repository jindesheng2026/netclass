# -*- coding: utf-8 -*-
import sys, re, csv, time
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
def norm(s):
    s=IMG.sub('',s or '')
    s=re.sub(u'[\\s\\u3000]','',s)
    return s
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    hit=[]; rej=0
    for qid,rid,seq,qt,st,an,name in rows:
        ns=norm(st); na=norm(an).rstrip('.')
        if not ns or len(na)<3: continue
        p=ns.rfind(na)
        if p<0: continue
        if not re.search(u'(为|是|等于|=)$', ns[max(0,p-6):p]): continue
        tail=ns[p+len(na):]
        if len(tail)>20: rej+=1; continue
        if re.search(u'(是|为)[。．]?$', tail): rej+=1; continue
        hit.append((qid,rid,seq,qt,ns[max(0,p-25):p+len(na)+len(tail)],name))
    print('出池题',len(hit),'卷',len({h[1] for h in hit}),'尾部过长/空位后置被排除',rej)
    print('含1769078',sum(1 for h in hit if h[0]==1769078))
    for h in hit[:10]: print('  ',h[0],h[4])
    p=r'E:\jin\netclass\data\export\题干泄答案_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','题干末段','卷名'])
        for h in sorted(hit,key=lambda x:(x[1],x[2])): w.writerow([h[0],h[1],h[2],h[3],clean(h[4]),clean(h[5])])
    print('台账',p,'耗时%.1f'%(time.time()-t0))
