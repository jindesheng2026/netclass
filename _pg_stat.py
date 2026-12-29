# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
LINE=re.compile(r'\n[ \t　]*页[ \t　]*(?=\n)')
P1=re.compile(r'(?<=…)\s*页\s+')
P2=re.compile(r'(?<=[。；，、）】])\s*页\s+')
P3=re.compile(r'\s+页\s+(?=则|下列|下列|请|求|若|该|这|其|已|如|所|现|已)')
SECT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
cnt={'line':0,'p1':0,'p2':0,'p3':0,'sect':0}
samp=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,stem,analysis from questions where pickable=1 and stem like '%页%'").fetchall()
for qid,st,an in rows:
    st=st or ''
    if LINE.search(st): cnt['line']+=1; samp.append((qid,'line',st))
    if P1.search(st): cnt['p1']+=1; samp.append((qid,'p1',st))
    if P2.search(st): cnt['p2']+=1; samp.append((qid,'p2',st))
    if P3.search(st): cnt['p3']+=1; samp.append((qid,'p3',st))
print('池内含页题:',len(rows),cnt)
rows2=0
with db.db() as c:
    rows2=c.execute("select count(*) from questions where pickable=1 and (stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%')").fetchone()[0]
print('池内【题型】候选:',rows2)
random.seed(31)
for k in ('line','p1','p2','p3'):
    arr=[s for s in samp if s[1]==k]
    if not arr: continue
    print('====',k,len(arr))
    for qid,t,st in random.sample(arr,min(4,len(arr))):
        print('  qid=%s %s'%(qid,(st or '').replace('\n','⏎')[:110]))
