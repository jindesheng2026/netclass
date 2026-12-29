# -*- coding: utf-8 -*-
import sys, re, collections, json
sys.path.insert(0,r'E:\jin\netclass')
import db
POW=re.compile(r'([a-z])(\d{1,2})(?=[+\-=*/÷⋅×)）])')
SUP=str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,options,analysis from questions where pickable=1").fetchall()
    tot=0; seg=0; samp=[]; bysub=collections.Counter()
    res={}
    for qid,rid,seq,st,op,al in rows:
        txt=(st or '')+(op or '')+(al or '')
        ms=list(POW.finditer(txt))
        if not ms: continue
        tot+=1; seg+=len(ms)
        if len(samp)<14:
            m=ms[0]
            samp.append((qid,rid,seq,txt[max(0,m.start()-40):m.start()+40].replace('\n','|')))
    print('池内含「字母+数字紧跟运算符」的题',tot,'| 处',seg)
    print('--- 抽样 14 ---')
    for x in samp: print('  q%d r%d s%d …%s…'%x)
