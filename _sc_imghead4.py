# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
EXT=re.compile(u'.(png|jpe?g|gif|bmp|wmf|emf)$', re.I)
ROOT=r'E:\jin\netclass\data\media'
_dirc={}
def ls(rid):
    if rid in _dirc: return _dirc[rid]
    p=os.path.join(ROOT,str(rid))
    v=sorted(os.listdir(p)) if os.path.isdir(p) else []
    _dirc[rid]=v; return v
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    A=[]; B=[]
    for qid,rid,st,op,an,anl in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            for m in re.finditer(u'【IMG:', f):
                seg=f[m.start():m.start()+160]
                if OK.match(seg): continue
                cut=re.split(u'】|\\n', seg[5:])[0]
                if EXT.search(cut.strip()): A.append((qid,rid,lab,cut.strip()))
                else: B.append((qid,rid,lab,cut))
    print('A 只缺】',len(A),' B 名被切',len(B))
    ok=0; amb=0; none=0; ex_ok=[]; ex_amb=[]; ex_none=[]
    for qid,rid,lab,cut in B:
        stem_=cut.rstrip(u'. ').rstrip(u'_')
        if not stem_: none+=1; ex_none.append((qid,rid,cut)); continue
        files=ls(rid)
        hit=[x for x in files if x.startswith(stem_)]
        if len(hit)==1: ok+=1; ex_ok.append((qid,rid,cut,hit[0]))
        elif len(hit)>1: amb+=1; ex_amb.append((qid,rid,cut,hit[:3]))
        else: none+=1; ex_none.append((qid,rid,cut))
    print('唯一可补',ok,' 多个候选',amb,' 零匹配',none)
    print()
    print('可补样本:')
    for x in ex_ok[:8]: print('  ',x[0],repr(x[2]),'→',x[3])
    print('多候选样本:')
    for x in ex_amb[:5]: print('  ',x[0],repr(x[2]),'→',x[3])
    print('零匹配样本:')
    for x in ex_none[:8]: print('  ',x[0],'rid',x[1],repr(x[2]))
