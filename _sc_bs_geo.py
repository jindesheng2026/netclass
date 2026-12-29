# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
GEO=re.compile(u'∵|∴|≌|∽|∥|∠')
BS=re.compile(u'\\\\\\s?(?:∠|[A-Z]{1,3}\\s?=\\s?|=)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hippo=[]; other=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or '\\' not in f: continue
            if GEO.search(f) and BS.search(f):
                k=len(BS.findall(f))
                hippo.append((qid,lab,k,f[f.index('\\'):f.index('\\')+50].replace('\n','⏎')))
            else:
                other.append((qid,lab))
    print('几何语境（可批候选）',len(hippo),'题',len(set(x[0] for x in hippo)))
    for h in hippo[:10]: print(' ',h[0],h[1],'x%d'%h[2],'|',h[3])
    print('非几何语境（不可批）',len(other),'题',len(set(x[0] for x in other)))
