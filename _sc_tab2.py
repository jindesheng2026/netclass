# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
def rows_of(st):
    out=[]
    for ln in (st or '').split('\n'):
        if ln.count('|')>=2: out.append(ln)
    return out
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    stat_head=0; stat_tail=0; samples=[]
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        rs=rows_of(st)
        if not rs: continue
        first=rs[0]; last=rs[-1]
        h=first.split('|')[0].strip()
        if len(h)>14 or re.search(u'[。．？：]', h):
            stat_head+=1
            if len(samples)<6: samples.append(('HEAD',qid,h[:60]))
        t=last.split('|')[-1].strip()
        m=re.match(u'^([0-9.\\u00a0]+)\\s+([^0-9]{4,})$', t)
        if m:
            stat_tail+=1
            if len(samples)<12: samples.append(('TAIL',qid,t[:70]))
print('名单题数:',len(ids))
print('表头首格带引导句(>14字或含句号):',stat_head)
print('末格「数字+长文字」:',stat_tail)
for s in samples: print(' ',s[0],s[1],'|',s[2].replace('\n','⏎'))
