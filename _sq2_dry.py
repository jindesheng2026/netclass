# -*- coding: utf-8 -*-
import sys, re, json, random
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'[0-9]([a-zA-Z])2(＋|\\+|-|－|;|；)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hits=[]
    for qid,rid,field in [(r[0],r[1],'stem') for r in c.execute("select id,resource_id from questions where pickable=1").fetchall()]:
        pass
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%2+%' or stem like '%2＋%' or stem like '%2-%' or stem like '%2－%' or analysis like '%2+%' or analysis like '%2＋%' or analysis like '%2-%' or analysis like '%2－%' or answer like '%2+%' or answer like '%2＋%')").fetchall()
    print('预筛',len(rows))
    for qid,rid,st,an,al in rows:
        for fld,txt in (('stem',st),('ans',an),('analysis',al)):
            if not txt: continue
            ms=PAT.findall(txt)
            if ms:
                ev=[]
                for m in PAT.finditer(txt):
                    s=max(0,m.start()-10); ev.append(txt[s:m.end()+8].replace('\n',' '))
                hits.append((qid,rid,fld,len(ms),ev[:2]))
    print('命中条数',len(hits),' 出现处',sum(h[3] for h in hits))
    random.seed(5)
    for h in random.sample(hits,16):
        print(h[0],h[1],h[2],h[3],'|',' // '.join(h[4]))
    json.dump([[h[0],h[1],h[2]] for h in hits],open(r'E:\jin\netclass\_sq2.json','w',encoding='utf-8'),ensure_ascii=False)
