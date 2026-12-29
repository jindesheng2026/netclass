# -*- coding: utf-8 -*-
import sys, re, csv, time
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
COND=re.compile(u'(那么|则|求|请|试|（2）|(2)|②|③|（3）)')
KNOWN=re.compile(u'(光在真空|真空中|标准大气压|常温|已知[^。]{0,20}(速度|密度|重力|常量)|空气中|水的密度|水的比热)')
def norm(s):
    s=IMG.sub('',s or '')
    return re.sub(u'[\\s\\u3000]','',s)
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer from questions q where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    ex=c.execute("select count(*) from sqlite_master where type='table' and name='_leak2_bak'").fetchone()[0]
    if not ex: c.execute('create table _leak2_bak as select * from questions where 0')
    plan=[]; skipk=0
    for qid,rid,seq,st,an in rows:
        na=norm(an).rstrip('.')
        if len(na)<3: continue
        s=st or ''; orig=s; dels=[]
        while len(dels)<5:
            spans=[(m.start(),m.end()) for m in IMG.finditer(s)]
            idx=[];o=[]
            for i,ch in enumerate(s):
                if any(a<=i<b for a,b in spans): continue
                if ch.isspace() or ch==u'\u3000': continue
                o.append(ch); idx.append(i)
            ns=''.join(o); found=None
            for m in re.finditer(re.escape(na), ns):
                p=m.start()
                if not re.search(u'(为|是|等于|=)$', ns[max(0,p-6):p]): continue
                if COND.search(ns[p+len(na):p+len(na)+25]): continue
                if KNOWN.search(ns[max(0,p-30):p+len(na)+10]): continue
                found=p; break
            if found is None: break
            s0=idx[found]; s1=idx[found+len(na)-1]+1
            dels.append(s[s0:s1])
            s=s[:s0]+'______'+s[s1:]
        if not dels: continue
        plan.append((qid,rid,seq,orig,s,dels))
    n=0
    for qid,rid,seq,orig,new,dels in plan:
        c.execute('insert into _leak2_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid]); n+=1
    c.commit()
    print('第二轮修 %d 题 | 备份 %d'%(n,c.execute('select count(*) from _leak2_bak').fetchone()[0]))
    p=r'E:\jin\netclass\data\export\题干泄答案_修复台账2_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','删除片段','改后题干'])
        for x in sorted(plan,key=lambda y:(y[1],y[2])): w.writerow([x[0],x[1],x[2],clean(' | '.join(x[5])),clean(x[4])])
    print('台账',p,'耗时%.1f'%(time.time()-t0))
