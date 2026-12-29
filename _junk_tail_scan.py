# -*- coding: utf-8 -*-
import sys, re, csv, time, collections
sys.path.insert(0, r'E:\jin\netclass')
import db
JUNK=[('孤立页字',re.compile(r'^页$')),
 ('共N页',re.compile(r'^共\s*\d+\s*页')),
 ('第N讲',re.compile(r'第\s*\d+\s*讲')),
 ('专题NN',re.compile(r'^专题\s*\d+')),
 ('分层练习',re.compile(r'分层练习')),
 ('预习讲义',re.compile(r'预习讲义')),
 ('专项练习',re.compile(r'专项练习')),
 ('题型N',re.compile(r'^题型\s*[一二三四五六七八九十\d]+')),
 ('版本括号',re.compile(r'[（(]\s*(学生版|解析版|教师版)'))]
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time(); tot=0; hit=0; cnt=collections.Counter(); subj=collections.Counter()
pk=collections.Counter(); rids=set(); rows=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur=c.execute('select id,resource_id,seq,sub,pickable,stem from questions')
    while True:
        batch=cur.fetchmany(2000)
        if not batch: break
        for q in batch:
            tot+=1
            lines=[x.strip() for x in (q[5] or '').split('\n') if x.strip()]
            if not lines: continue
            tags=[]
            for ln in lines[-2:]:
                for name,rx in JUNK:
                    if rx.search(ln): tags.append(name+':'+ln[:40])
            if tags:
                hit+=1; cnt[tags[0].split(':')[0]]+=1; subj[q[3] or '?']+=1
                pk[q[4]]+=1; rids.add(q[1])
                rows.append((q[1],q[0],q[2],q[3],q[4],' ; '.join(tags),clean(q[5])[-160:]))
print('总题',tot,'命中',hit,'占比 %.2f%%'%(hit*100.0/max(tot,1)),'涉卷',len(rids),'用时%.0fs'%(time.time()-t0))
print('判据',cnt.most_common())
print('学科',subj.most_common(6))
print('pickable',pk.most_common())
p=r'E:\jin\netclass\data\export\题干尾部页脚扫描_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','seq','sub','pickable','命中','尾部原文'])
    w.writerows(rows)
print('->',p)
for r in rows[:12]:
    print('\nrid=%s seq=%s [%s]' % (r[0],r[2],r[5]))
    print('  ...', r[6].replace('\n',' / ')[:120])
