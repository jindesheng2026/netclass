# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
POW=re.compile(r'([a-z])(\d{1,2})(?=[+\-=⋅·÷*/)])')
POWOP=re.compile(r'[⋅·÷]')
SUPCH=re.compile(u'[²³⁴⁵⁶⁷⁸⁹¹⁰]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,options,analysis from questions where pickable=1").fetchall()
    nA=0; cA=0; sampA=[]
    nB=0; cB=0; sampB=[]
    for qid,rid,seq,st,op,al in rows:
        txt=(st or '')+(op or '')+(al or '')
        ms=list(POW.finditer(txt))
        if not ms: continue
        if POWOP.search(txt):
            nA+=1; cA+=len(ms)
            if len(sampA)<10:
                m=ms[0]; sampA.append((qid,rid,seq,txt[max(0,m.start()-45):m.start()+45].replace('\n','|')))
        elif SUPCH.search(txt):
            nB+=1; cB+=len(ms)
            if len(sampB)<10:
                m=ms[0]; sampB.append((qid,rid,seq,txt[max(0,m.start()-45):m.start()+45].replace('\n','|')))
    print('A 含 ⋅/·/÷ 且字母+数字',nA,'题 /',cA,'处')
    for x in sampA: print('   q%d r%d s%d …%s…'%x)
    print()
    print('B 已有 Unicode 上标 且 字母+数字',nB,'题 /',cB,'处')
    for x in sampB: print('   q%d r%d s%d …%s…'%x)
