# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
PAT=re.compile(u'（[﹣－-]1）(20[0-3][0-9])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    print('扫描',len(rows))
    hit=[]
    for qid,st,op,an,anl in rows:
        fields={'stem':st,'analysis':anl,'answer':an}
        if op:
            try: arr=json.loads(op)
            except Exception: arr=[]
            for i,x in enumerate(arr if isinstance(arr,list) else []):
                fields['opt%d'%i]=x
        for k,v in fields.items():
            if not v or not isinstance(v,str): continue
            for m in PAT.finditer(v):
                hit.append((qid,k,m.group(0)))
    print('命中条目',len(hit),'涉及题',len(set(h[0] for h in hit)))
    from collections import Counter
    print(Counter(h[2] for h in hit).most_common(12))
    for qid,k,g in hit[:10]:
        print(qid,k,g)
