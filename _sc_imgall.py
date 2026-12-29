# -*- coding: utf-8 -*-
import sys, re, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]*)】')
HAN=re.compile(r'[\u4e00-\u9fff]')
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis,qtype from questions where pickable=1").fetchall()
cand=[]
for qid,rid,seq,st,al,qt in rows:
    s=st or ''
    nimg=len(IMG.findall(s)); nhan=len(HAN.findall(s))
    if nimg>=3 and nhan<=20: cand.append((qid,rid,seq,qt,nimg,nhan,s,al or ''))
print('题干全图（IMG>=3 且汉字<=20）',len(cand),'涉及卷',len(set(x[1] for x in cand)))
print('  IMG总数',sum(x[4] for x in cand))
q=collections.Counter(x[3] for x in cand); print('  题型',dict(q))
print('  汉字分布',collections.Counter(x[5] for x in cand).most_common(6))
