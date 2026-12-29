# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
A=re.compile(r'(\d+(?:\.\d+)?)\s*×\s*10(\d{1,3})(?![\d.])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,sub,stem,options,answer,qtype from questions where pickable=1").fetchall()
    hit=[]; subj=collections.Counter(); pat=collections.Counter()
    for qid,rid,sj,st,op,an,qt in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=A.findall(txt)
        if not ms: continue
        # 系数合规性
        coefs=set(m[0] for m in ms)
        ok=all(1<=float(x)<10 for x in coefs)
        hit.append((qid,sj,ok,ms,qt))
        subj[sj]+=1
        for m in ms: pat[m[0]+'×10'+m[1]]+=1
    print('×10^n 族 命中题',len(hit))
    print('学科',dict(subj))
    print('系数全部合规(1<=c<10)的题',sum(1 for h in hit if h[2]),'| 有不合规系数',sum(1 for h in hit if not h[2]))
    print('指数位数分布',collections.Counter(len(m[1]) for h in hit for m in h[3]))
    print('常见式样 top12')
    for k,n in pat.most_common(12): print('  ',k,n)
    print('--- 抽样 6 ---')
    for qid,sj,ok,ms,qt in hit[:6]:
        print(' ',qid,sj,'ok' if ok else 'ODD','|',ms,'|',qt)
