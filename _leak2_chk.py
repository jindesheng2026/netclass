# -*- coding: utf-8 -*-
import sys, re, time, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
COND=re.compile(u'(那么|则|求|请|试|（2）|(2)|②|③|（3）)')
KNOWN=re.compile(u'(光在真空|真空中|标准大气压|常温|已知.*(速度|密度|重力|常量)|空气中|g[＝=]10|水的密度|水的比热)')
def norm(s):
    s=IMG.sub('',s or '')
    return re.sub(u'[\\s\\u3000]','',s)
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer from questions q where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    out=[]
    for qid,rid,seq,st,an in rows:
        na=norm(an).rstrip('.')
        if len(na)<3: continue
        s=st or ''; dels=[]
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
                found=p; break
            if found is None: break
            s0=idx[found]; s1=idx[found+len(na)-1]+1
            dels.append(ns[max(0,found-28):found+len(na)+6])
            s=s[:s0]+'______'+s[s1:]
        if not dels: continue
        out.append((qid,rid,seq,len(dels),dels,s,st))
    print('本轮题',len(out))
    sus=[x for x in out if any(KNOWN.search(d) for d in x[4])]
    print('疑似误伤(已知常量)',len(sus))
    for x in sus[:20]: print('  疑',x[0],x[4][0])
    print('--- 全量清单 ---')
    for x in out:
        print('%s r%s s%s | %s'%(x[0],x[1],x[2],' ‖ '.join(x[4])))
