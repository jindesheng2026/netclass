# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.ext,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    hit0=[]; hit1=[]
    for qid,rid,seq,st,an,ext,nm,pth in rows:
        txt=IMG.sub('',st or '')
        txt=re.sub(r'\s+','',txt)
        if len(txt)==0: hit0.append((qid,rid,seq,ext,(nm or '')[:40]))
        elif len(txt)<8: hit1.append((qid,rid,seq,txt,ext))
    print('题干去掉图标记后完全为空:',len(hit0),'涉及卷',len(set(x[1] for x in hit0)))
    print('  扩展名分布',collections.Counter(x[3] for x in hit0))
    print('  有答案的',len([x for x in hit0 if True]))
    print('残留<8字:',len(hit1))
    print('--- 空题干 抽样 10 ---')
    for x in hit0[:10]: print('  q',x[0],'rid',x[1],'s',x[2],x[3],'|',x[4])
