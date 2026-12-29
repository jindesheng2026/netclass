# -*- coding: utf-8 -*-
import sys, re, json, collections, time
sys.path.insert(0,r'E:\jin\netclass')
import db
t=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; emptyn=0; bykind=collections.Counter(); samp=[]
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.answer,q.stem,q.opts_bad from questions q where q.pickable=1 and q.qtype='choice'").fetchall()
    print('choice 池内',len(rows))
    for qid,rid,seq,op,an,st,ob in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or not arr: continue
        tot+=1
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if emp:
            emptyn+=1; bykind['n%d_emp%d'%(len(arr),len(emp))]+=1
            if len(samp)<15: samp.append((qid,rid,seq,len(arr),emp,op))
    print('有选项的 choice 题',tot,'其中含空项',emptyn)
    print('形态',bykind.most_common(8))
    for s in samp: print(' ',s[0],'r%s s%s'%(s[1],s[2]),'len%s emp%s'%(s[3],s[4]),'|',(s[5] or '')[:120])
    print('耗时%.1f'%(time.time()-t))
