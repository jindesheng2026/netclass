# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import db
SRC=re.compile(u'^\\s*（\\s*(20\\d\\d|2\\d\\s*[-–]\\s*2\\d)')
TITLE=re.compile(u'^[\\u4e00-\\u9fffA-Za-z、\\-－—\\s]{2,14}$')
VERB=re.compile(u'^(了解|知道|理解|掌握|会画|能根据|能判断|能运用|认识)')
DEF=re.compile(u'(叫做|称为|是指|就是|定义|概念|口诀)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select id,resource_id,seq,stem,options from questions where pickable=1').fetchall()
    print('池内',len(rows))
    hits=[]
    for qid,rid,seq,st,op in rows:
        st=st or ''
        if SRC.match(st): continue
        lines=[l.strip() for l in st.split('\n') if l.strip()]
        if not lines: continue
        first=lines[0]
        # A
        if u'【知识梳理】' in st[:300] or u'教学目标' in st[:200] or u'学习目标' in st[:200]:
            hits.append((qid,rid,seq,'A',st)); continue
        # C：句首动词
        if VERB.match(first) and len(st)<1500:
            hits.append((qid,rid,seq,'C',st)); continue
        # B：短标题 + 定义行
        if TITLE.match(first) and len(lines)>=2 and DEF.search(st[:600]) and not re.search(u'如图|（\\s*）|（）',st[:200]):
            hits.append((qid,rid,seq,'B',st))
    print('命中',len(hits),'  A=%d B=%d C=%d'%(len([h for h in hits if h[3]=='A']),len([h for h in hits if h[3]=='B']),len([h for h in hits if h[3]=='C'])))
    for h in hits[:20]:
        print(h[3],h[0],h[1],h[2],repr(h[4][:70]))
    json.dump([[h[0],h[1],h[2],h[3]] for h in hits],open(r'E:\jin\netclass\_teach2.json','w',encoding='utf-8'),ensure_ascii=False)
