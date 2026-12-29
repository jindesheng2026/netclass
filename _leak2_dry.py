# -*- coding: utf-8 -*-
import sys, re, time
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
COND=re.compile(u'(那么|则|求|请|试|（2）|(2)|②|③|（3）)')
def norm(s):
    s=IMG.sub('',s or '')
    return re.sub(u'[\\s\\u3000]','',s)
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer from questions q where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    cand=[]; tot=0
    for qid,rid,seq,st,an in rows:
        na=norm(an).rstrip('.')
        if len(na)<3: continue
        s=st or ''
        cnt=0
        while True:
            spans=[(m.start(),m.end()) for m in IMG.finditer(s)]
            idx=[];out=[]
            for i,ch in enumerate(s):
                if any(a<=i<b for a,b in spans): continue
                if ch.isspace() or ch==u'\u3000': continue
                out.append(ch); idx.append(i)
            ns=''.join(out)
            found=None
            for m in re.finditer(re.escape(na), ns):
                p=m.start()
                if not re.search(u'(为|是|等于|=)$', ns[max(0,p-6):p]): continue
                if COND.search(ns[p+len(na):p+len(na)+25]): continue
                found=p; break
            if found is None: break
            cnt+=1; tot+=1
            s0=idx[found]; s1=idx[found+len(na)-1]+1
            s=s[:s0]+'______'+s[s1:]
            if cnt>4: break
        if cnt: cand.append((qid,rid,seq,cnt,s))
    print('本轮可再修题',len(cand),'处数',tot,'耗时%.1f'%(time.time()-t0))
    for x in cand[:12]:
        print('--',x[0],'x%d'%x[3]); print('  ',x[4].replace('\n',' ')[:170])
