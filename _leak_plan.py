# -*- coding: utf-8 -*-
import sys, re, csv, time
sys.path.insert(0,r'E:\jin\netclass')
import db
def compact(s):
    idx=[]; out=[]
    for i,ch in enumerate(s):
        if ch.isspace() or ch==u'\u3000': continue
        out.append(ch); idx.append(i)
    return ''.join(out), idx
def normc(s):
    return s.replace('＝','=').replace('，',',').replace('．','.').replace('。','.')
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    plan=[]; skip={'img':0,'multi':0,'imgans':0}
    for qid,rid,seq,qt,st,an,name,subj in rows:
        if not st or not an: continue
        if '【IMG' in an: skip['imgans']+=1; continue
        cs,idx=compact(st); cn=normc(cs); na=normc(compact(an)[0]).rstrip('.')
        if len(na)<3: continue
        p=cn.rfind(na)
        if p<0: continue
        pre=cn[max(0,p-6):p]
        if not re.search(u'(为|是|等于|=)$',pre): continue
        s0=idx[p]; s1=idx[p+len(na)-1]+1
        seg=st[s0:s1]
        if '【IMG' in seg or '如图' in seg: skip['img']+=1; continue
        new=st[:s0]+'______'+st[s1:]
        plan.append((qid,rid,seq,seg,new,st,qt,name))
    print('可修',len(plan),'跳过',skip,'耗时%.1f'%(time.time()-t0))
    import collections
    print('卷数',len({x[1] for x in plan}))
    for x in plan[:25]:
        print('--%s rid%s seq%s %s'%(x[0],x[1],x[2],x[5]))
        print('   删:',x[3])
    p=r'E:\jin\netclass\data\export\题干泄答案_修复dry_20261213.csv'
    def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','删除片段','改后题干','卷名'])
        for x in plan: w.writerow([x[0],x[1],x[2],clean(x[3]),clean(x[4]),clean(x[6])])
    print('dry台账',p)
