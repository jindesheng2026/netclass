# -*- coding: utf-8 -*-
import sys, re, csv, time
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(u'[\\s\\u3000]','',s or '')
    return s.replace('＝','=').replace('，',',').replace('．','.').replace('。','.')
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    hit=[]
    for qid,rid,seq,qt,st,an,name,subj in rows:
        ns=norm(st); na=norm(an).rstrip('.')
        if not ns or len(na)<3: continue
        p=ns.rfind(na)
        if p<0: continue
        if not re.search(u'(为|是|等于|=)$', ns[max(0,p-6):p]): continue
        hit.append((qid,rid,seq,qt,ns[max(0,p-25):p+len(na)+8],name))
    print('出池题',len(hit),'卷',len({h[1] for h in hit}),'耗时%.1f'%(time.time()-t0))
    print('含本题',sum(1 for h in hit if h[0]==1769078))
    p=r'E:\jin\netclass\data\export\题干泄答案_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','题干末段','卷名'])
        for h in sorted(hit,key=lambda x:(x[1],x[2])):
            w.writerow([h[0],h[1],h[2],h[3],clean(h[4]),clean(h[5])])
    print('台账',p)
