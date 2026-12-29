# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
FOOT='学生版|解析版|分层练习|同步练习|综合测试|专题 ?0?5?|考点训练|难点 ?0?8?|第 ?[0-9一二三四五六七八九十]+ ?讲|资料库'
LINE=re.compile(r'\n[ \t　]*页[ \t　]*\n(?:[^\n]{0,60}(?:%s)[^\n]*\n)?'%FOOT)
P2=re.compile(r'(?<=[。；，、）】])\s*页\s+(?:【IMG[^】]*】|[^\n]{0,60}(?:%s)[^\n]*)'%FOOT)
SECT=re.compile(r'\s*【\s*(题型|考点|知识点|例)\s*[0-9一二三四五六七八九十]*[^】]*】\s*$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,stem from questions where pickable=1 and (stem like '%页%' or stem like '%【题型%' or stem like '%【考点%' or stem like '%【知识点%' or stem like '%【例%')").fetchall()
cnt=collections.Counter(); ex=collections.defaultdict(list)
for qid,st in rows:
    st=st or ''
    m=None
    if LINE.search(st): cnt['LINE']+=1; m=LINE.search(st)
    elif P2.search(st): cnt['P2']+=1; m=P2.search(st)
    if SECT.search(st):
        cnt['SECT-'+SECT.search(st).group(1)]+=1
        if not m: m=SECT.search(st)
    if m and len(ex['x'])<0: pass
    if m:
        a=max(0,m.start()-25); b=m.end()+18
        ex['all'].append((qid,cnt.list if False else None,st[a:b]))
print(cnt)
for qid,_,frag in ex['all'][:12]:
    print('qid=%s …%s…'%(qid,frag.replace('\n','⏎')))
