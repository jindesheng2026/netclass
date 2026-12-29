# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(了解|知道|理解|掌握|会画|能根据|能判断|记忆口诀|知识梳理|知识要点)')
SRC=re.compile(u'（\\s*(20\\d\\d|2\\d\\s*[-–]\\s*2\\d|20\\d\\d)')
TEACH=re.compile(u'(教学目标|学习目标|【知识梳理】|【重难归纳】)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select id,resource_id,seq,stem from questions where pickable=1').fetchall()
    print('池内',len(rows))
    hit=[]
    for qid,rid,seq,st in rows:
        st=st or ''
        head=st[:40]
        if SRC.search(head): continue
        if TEACH.search(st[:200]): hit.append((qid,rid,seq,st)); continue
        if PAT.search(head) and len(st)<1200 and not re.search(u'（\\s*）|（\\s*\\s*）',st[:200]):
            hit.append((qid,rid,seq,st))
    print('命中',len(hit))
    for qid,rid,seq,st in hit[:15]:
        print(qid,rid,seq,repr(st[:80]))
    import json
    open(r'E:\jin\netclass\_teach_hit.json','w',encoding='utf-8').write(json.dumps([[h[0],h[1],h[2]] for h in hit]))
