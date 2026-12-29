# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
EX=re.compile(u'^\\s*[【\\[]\\s*例\\s*\\d*\\s*[】\\]]')
EX2=re.compile(u'^\\s*例\\s*\\d+\\s*[.．、:：]')
ANS=re.compile(u'【答案】|【解析】|【详解】|【分析】|【解答】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n1=n2=0; qs=set(); vol=Counter(); samp=[]; both=0
    for qid,st,rid,rname,subj,pick,qt in c.execute("select q.id,q.stem,q.resource_id,r.name,r.subject,q.pickable,q.qtype from questions q join resources r on r.id=q.resource_id"):
        if not st: continue
        m=EX.match(st) or EX2.match(st)
        if not m: continue
        n1+=1; qs.add(qid); vol[rname]+=1
        if ANS.search(st): both+=1
        if len(samp)<14 and (pick or 1):
            samp.append((qid,rid,rname[:34],pick,qt,st[:90].replace(chr(10),'~')))
    print('stem 以【例N】/例N. 开头',n1,'题')
    print('  其中 stem 内还含【答案】/【解析】标记',both)
    print('  覆盖卷',len(vol),'| 卷内条数 top8:',vol.most_common(8))
    print('pickable 分布: 见抽样')
    print()
    for s in samp: print(' #%d rid%d pick=%s %s | %s'%(s[0],s[1],s[3],s[4],s[2]))
    print('  ',s[5])
