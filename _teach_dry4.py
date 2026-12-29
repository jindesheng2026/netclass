# -*- coding: utf-8 -*-
import sys, re, json, random
sys.path.insert(0,r'E:\jin\netclass')
import db
SRC=re.compile(u'^\\s*（\\s*(20\\d\\d|2\\d\\s*[-–]\\s*2\\d)')
TITLE=re.compile(u'^[\\u4e00-\\u9fffA-Za-z、\\-－—\\s]{2,14}$')
VERB=re.compile(u'^(了解|知道|理解|掌握|会画|能根据|能判断|能运用|认识)')
DEF=re.compile(u'(叫做|称为|是指|就是|定义|概念|口诀)')
ASK=re.compile(u'(____|＿＿|下列|如图|求证|计算|判断|选出|填入|填上|写出|解答|回答|说明理由|（）|（\\s*）|？|\\?|文中|画线|第[一二三四五六七八九十0-9]{1,2}段|作者|这句话|结合[上下]文|句子)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select id,resource_id,seq,stem from questions where pickable=1').fetchall()
    hits=[]
    for qid,rid,seq,st in rows:
        st=st or ''
        if SRC.match(st): continue
        lines=[l.strip() for l in st.split('\n') if l.strip()]
        if not lines: continue
        first=lines[0]
        if ASK.search(st[:600]): continue
        k=None
        if u'【知识梳理】' in st[:300] or u'教学目标' in st[:200] or u'学习目标' in st[:200]:
            k='A'
        elif VERB.match(first) and len(first)<=40 and len(st)<1500:
            k='C'
        elif TITLE.match(first) and len(lines)>=2 and DEF.search(st[:600]):
            k='B'
        if k: hits.append((qid,rid,seq,k,st))
    print('v4 命中',len(hits),'A=%d B=%d C=%d'%(len([h for h in hits if h[3]=='A']),len([h for h in hits if h[3]=='B']),len([h for h in hits if h[3]=='C'])))
    random.seed(21)
    for h in random.sample(hits,12):
        print('='*68); print(h[3],h[0],'rid=%s seq=%s'%(h[1],h[2]))
        print(repr(h[4][:130]))
    json.dump([[h[0],h[1],h[2],h[3]] for h in hits],open(r'E:\jin\netclass\_teach4.json','w',encoding='utf-8'),ensure_ascii=False)
