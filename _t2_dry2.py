# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(?<![0-9])([0-9a-zA-Z])t2(＋|\\+|-|－|;|；)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%t2%' or analysis like '%t2%' or answer like '%t2%')").fetchall()
    tot=0; occ=0; ev=[]
    for qid,rid,st,an,al in rows:
        for fld,txt in (('stem',st),('ans',an),('analysis',al)):
            if not txt: continue
            m=PAT.findall(txt)
            if m:
                tot+=1; occ+=len(m)
                s=PAT.search(txt); ev.append((qid,rid,fld,txt[max(0,s.start()-14):s.end()+10].replace('\n',' ')))
    print('收紧后 题',tot,'处',occ)
    for e in ev[:18]: print(e[0],e[1],e[2],'|',e[3])
