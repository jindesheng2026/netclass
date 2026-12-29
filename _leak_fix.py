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
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis from questions q where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    plan=[]
    for qid,rid,seq,st,an,al in rows:
        if not st or not an: continue
        na=norm(an).rstrip('.')
        if len(na)<3: continue
        # 建原串索引映射（跳过 IMG 区间与空白）
        spans=[(m.start(),m.end()) for m in IMG.finditer(st)]
        idx=[];out=[]
        for i,ch in enumerate(st):
            if any(a<=i<b for a,b in spans): continue
            if ch.isspace() or ch==u'\u3000': continue
            out.append(ch); idx.append(i)
        ns=''.join(out)
        p=ns.rfind(na)
        if p<0: continue
        if not re.search(u'(为|是|等于|=)$', ns[max(0,p-6):p]): continue
        tail=ns[p+len(na):]
        if len(tail)>20: continue
        if re.search(u'(是|为)[。．]?$', tail): continue
        s0=idx[p]; s1=idx[p+len(na)-1]+1
        seg=st[s0:s1]
        new=st[:s0]+'______'+st[s1:]
        plan.append((qid,rid,seq,st,new,seg,an,al))
    print('待修',len(plan),'卷',len({x[1] for x in plan}))
    for x in plan[:18]:
        print('--',x[0],'删[%s]'%x[5].replace('\n',' '))
        print('   ',x[4].replace('\n',' ')[:150])
    ex=c.execute("select count(*) from sqlite_master where type='table' and name='_leak_bak'").fetchone()[0]
    if not ex: c.execute('create table _leak_bak as select * from questions where 0')
    n=0
    for qid,rid,seq,st,new,seg,an,al in plan:
        c.execute('insert into _leak_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        n+=1
    c.commit()
    bak=c.execute('select count(*) from _leak_bak').fetchone()[0]
    print('已修 %d | 备份 %d | 池内 %d'%(n,bak,c.execute('select count(*) from questions where pickable=1').fetchone()[0]))
    p=r'E:\jin\netclass\data\export\题干泄答案_修复台账_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','删除片段','改后题干'])
        for x in sorted(plan,key=lambda y:(y[1],y[2])): w.writerow([x[0],x[1],x[2],clean(x[5]),clean(x[4])])
    print('台账',p,'耗时%.1f'%(time.time()-t0))
