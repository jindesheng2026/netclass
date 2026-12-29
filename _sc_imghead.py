# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
OK=re.compile(u'【IMG:([^】]+)】')
ANY=re.compile(u'[【\\[]\\s*IMG[^】\\]]{0,80}')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    allc=0; okc=0; qset=set(); forms=Counter(); samples=[]
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or 'IMG' not in f: continue
            a=len(ANY.findall(f)); o=len(OK.findall(f))
            if a>o:
                allc+=a-o; qset.add(qid)
                for m in ANY.finditer(f):
                    tail=m.group(0)
                    if not tail.endswith(u'】') and not tail.endswith(u']'):
                        forms[tail[:40]]+=1
                        if len(samples)<12: samples.append((qid,lab,f[max(0,m.start()-20):m.start()+50].replace(chr(10),'~')))
    print('IMG 总标记',allc+okc,'| 完整',sum(len(OK.findall(f)) for f in []) or '见下')
    print('断头形态',allc,'处',len(qset),'题')
    print('形态 top15:')
    for k,v in forms.most_common(15): print('   ',repr(k),v)
    print('样本:')
    for s in samples: print('  ',s[0],s[1],'|',s[2])
