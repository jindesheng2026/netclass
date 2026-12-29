# -*- coding: utf-8 -*-
import sys, re, collections, time
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(u'[\\s\\u3000]','',s or '')
    s=s.replace('＝','=').replace('，',',').replace('．','.').replace('。','.')
    return s
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    print('候选',len(rows),'耗时%.1f'%(time.time()-t0))
    hit=[]
    for qid,rid,seq,qt,st,an,name,subj in rows:
        ns=norm(st); na=norm(an)
        if not ns or not na: continue
        # 去掉 answer 末尾句点
        na2=na.rstrip('.')
        if len(na2)<3: continue
        idx=ns.rfind(na2)
        if idx<0: continue
        pre=ns[max(0,idx-6):idx]
        if not re.search(u'(为|是|等于|=)$', pre): continue
        hit.append((qid,rid,seq,qt,pre[-1] if pre else '',ns[max(0,idx-30):idx+len(na2)+6],len(ns)))
    print('命中',len(hit),'耗时%.1f'%(time.time()-t0))
    bysub=collections.Counter(); byrid=collections.Counter()
    for h in hit: byrid[h[1]]+=1
    print('卷数',len(byrid),'前10:',byrid.most_common(10))
    for h in hit[:20]:
        print(' ',h[0],h[1],h[2],h[3],'|',h[5])
