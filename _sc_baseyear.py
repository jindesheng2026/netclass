# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'([A-Za-z）)\\]])(20[0-3][0-9])(?=[﹣+＝=．。，,；;×÷\\s）\\]|$])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1").fetchall()
    cnt=0; ids=set(); samples=[]
    for qid,st,anl in rows:
        for f in (st,anl):
            if not f: continue
            for m in PAT.finditer(f):
                cnt+=1; ids.add(qid)
                if len(samples)<12: samples.append((qid,f[max(0,m.start()-22):m.end()+8].replace('\n',' ')))
    print('基后直连年份 命中',cnt,'涉及题',len(ids))
    for s in samples: print(' ',s[0],'|',s[1])
