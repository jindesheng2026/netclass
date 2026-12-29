# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
FP=re.compile(r'\(\s*(-?\d+)\s*\)\s*/\s*\(\s*(-?\d+)\s*\)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0; tot=0; fields={}
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        hit=False
        for lab,f in (('stem',st),('options',op),('answer',an),('analysis',anl)):
            if not f: continue
            k=len(FP.findall(f))
            if k:
                hit=True; fields[lab]=fields.get(lab,0)+k; tot+=k
        if hit: n+=1
    print('§111 形态残留：%d 题 / %d 处'%(n,tot),fields)
