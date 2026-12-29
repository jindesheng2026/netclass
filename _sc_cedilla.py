# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
CC=re.compile(u'([^\\s\\u4e00-\\u9fff]{0,6})\u00b8([^\\s\\u4e00-\\u9fff]{0,6})')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; qs=set(); forms=Counter(); samples=[]
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'\u00b8' not in f: continue
            for m in CC.finditer(f):
                tot+=1; qs.add(qid)
                forms[m.group(1).strip()+' ¸ '+m.group(2).strip()]+=1
                if len(samples)<22: samples.append((qid,lab,m.group(0)))
    print('¸ 出现',tot,'处',len(qs),'题')
    print('形态 top20:')
    for k,v in forms.most_common(20): print('   ',repr(k),v)
    print()
    print('抽样:')
    for s in samples: print('  ',s[0],s[1],'|',repr(s[2]))
