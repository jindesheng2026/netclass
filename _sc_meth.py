# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
METH=re.compile(r'(设出未知数|方程思想|难点是|注意分类讨论|思想方法|方法总结|解题思路|思路点拨|技巧|步骤|小结|知识点|要点|注意：)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,answer,analysis,qtype from questions where pickable=1 and length(answer)>0 and length(analysis)>0").fetchall()
    g=collections.defaultdict(list)
    for qid,rid,seq,st,an,al,qt in rows:
        g[(rid,(an or '').strip(),(al or '').strip())].append((qid,seq,st or '',qt))
    cand=[]
    for k,v in g.items():
        if len(v)<2: continue
        sts=set(x[2] for x in v)
        if len(sts)==1: continue
        for x in v:
            s=x[2]
            if METH.search(s[:40]) and len(s)<200:
                cand.append((x[0],k[0],x[1],s[:60].replace('\n','⏎'),[y[0] for y in v if y[0]!=x[0]][:3]))
    print('A族 方法段占stem 且答案解析与同卷另题相同:',len(cand),'涉及卷',len(set(x[1] for x in cand)))
    for x in cand[:12]: print(' ',x[0],'rid',x[1],'s',x[2],'|',x[3],'| 同源',x[4])
    # B族：analysis 吞下一题
    NEXT=re.compile(r'(【变式|【例|【练习|【针对训练|（20\d\d·|\(20\d\d·)')
    cnt=0; samp=[]
    for qid,rid,seq,st,an,al,qt in rows:
        m=NEXT.search(al or '')
        if m and m.start()>40:
            cnt+=1
            if len(samp)<8: samp.append((qid,rid,seq,(al or '')[m.start():m.start()+60].replace('\n','⏎')))
    print()
    print('B族 analysis 内出现下一题标记:',cnt)
    for x in samp: print(' ',x[0],'rid',x[1],'s',x[2],'|',x[3])
