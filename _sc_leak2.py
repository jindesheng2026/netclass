# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
L1=re.compile(u'故答案为')
L2=re.compile(u'故选\\s*[：:]\\s*[A-DＡ-Ｄ]')
L3=re.compile(u'(?<![回问请作答解])(?<!应)答\\s*[：:]\\s*\\S')
L4=re.compile(u'(?<![参])答案\\s*[：:]\\s*\\S')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,qtype,stem,answer from questions where pickable=1").fetchall()
cnt=collections.Counter(); ex=collections.defaultdict(list); qids=set()
for qid,rid,seq,qt,st,ans in rows:
    s=st or ''
    for lab,p in (('L1 故答案为',L1),('L2 故选X',L2),('L3 答：',L3),('L4 答案：',L4)):
        m=p.search(s)
        if m:
            cnt[lab]+=1; qids.add(qid)
            if len(ex[lab])<5: ex[lab].append((qid,rid,seq,qt,s[max(0,m.start()-40):m.start()+50].replace('\n','⏎'),(ans or '')[:24]))
print('池内命中（去重题）',len(qids))
for k,v in cnt.items(): print(' ',k,v)
for k in ex:
    print('---',k)
    for x in ex[k]: print('  q%d r%d s%d %s\n    …%s…\n    ans=%s'%x)
