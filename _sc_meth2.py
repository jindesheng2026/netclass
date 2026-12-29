# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
KW=re.compile(r'^(设出|方程思想|难点是|注意|方法|思想|思路|技巧|小结|知识点|要点|分析|总结|解法|步骤)')
FIG=re.compile(r'如图|【IMG:|（\s*）|下列|已知|若|则|求')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,answer,analysis,qtype from questions where pickable=1").fetchall()
    ansmap=collections.defaultdict(dict)  # rid -> ans -> [qid]
    for qid,rid,seq,st,an,al,qt in rows:
        if an: ansmap[rid].setdefault(an.strip()[:30],[]).append(qid)
    cand=[]
    for qid,rid,seq,st,an,al,qt in rows:
        s=st or ''
        if not s.strip(): continue
        if len(s)>250: continue
        first=s.split('\n')[0].strip()
        if len(first)>16: continue
        if not KW.match(first): continue
        if FIG.search(s): continue
        if qt not in ('solve','fill','choice','answer','judge'): continue
        bro=ansmap[rid].get((an or '').strip()[:30],[])
        same=[x for x in bro if x!=qid] if an else []
        cand.append((qid,rid,seq,first,Qt:=qt,same[:3],len(s),bool(an)))
    print('A族 候选',len(cand),'涉及卷',len(set(x[1] for x in cand)))
    print('  有同卷同答案兄弟',sum(1 for x in cand if x[5]),'无兄弟',sum(1 for x in cand if not x[5]))
    for x in cand[:20]: print(' ',x[0],'rid',x[1],'s',x[2],x[4],'|',x[3],'| len',x[6],'| 兄弟',x[5])
