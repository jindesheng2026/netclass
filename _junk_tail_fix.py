# -*- coding: utf-8 -*-
import sys, re, csv, time, collections
sys.path.insert(0, r'E:\jin\netclass')
import db
JR=[re.compile(r'^页$'), re.compile(r'^共\s*\d+\s*页$'), re.compile(r'第\s*\d+\s*讲'), re.compile(r'^专题\s*\d+'),
    re.compile(r'^考点\s*\d+[^:：]'), re.compile(r'^题型\s*[一二三四五六七八九十\d]+'), re.compile(r'分层练习'),
    re.compile(r'预习讲义'), re.compile(r'专项练习'), re.compile(r'[（(]\s*(学生版|解析版|教师版)')]
def isjunk(ln):
    s=ln.strip()
    if not s or len(s)>40: return False
    if '【来源】' in s or '来源:' in s: return False
    if re.search(r'例题|分析|点评|解答|解析：|考查知识点|答：|解：', s): return False
    return any(rx.search(s) for rx in JR)
def strip_tail(stem):
    lines=(stem or '').split('\n')
    k=len(lines)
    while k>0 and isjunk(lines[k-1]): k-=1
    n=len(lines)-k
    if n==0: return None,0
    nk='\n'.join(lines[:k]).strip()
    return (nk if len(nk)>=12 else None), n
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time(); tot=0; hit=0; rows=[]; rids=set(); pk=collections.Counter(); cnt=collections.Counter(); hasAns=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur=c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b=cur.fetchmany(2000)
        if not b: break
        for q in b:
            tot+=1
            s=q[4] or ''
            if ('【考查知识点】' in s) or ('【分析】' in s) or ('【解答】' in s): hasAns+=1
            ns,n=strip_tail(s)
            if not ns: continue
            hit+=1; rids.add(q[1]); pk[q[3]]+=1; cnt[n]+=1
            rows.append((q[1],q[0],q[2],q[3],n,clean(s),clean(ns)))
print('总',tot,'可剥离',hit,'约%.2f%%'%(hit*100.0/tot),'涉卷',len(rids),'行数',cnt.most_common(),'%.0fs'%(time.time()-t0))
print('pickable',pk.most_common())
print('另一条线 stem含【考查知识点】/【分析】/【解答】',hasAns,'条 约%.2f%%'%(hasAns*100.0/tot))
p=r'E:\jin\netclass\data\export\题干尾部页脚剥离_dry_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','seq','pickable','剥离行数','旧题干','新题干'])
    w.writerows(rows)
print('->',p)
import random
random.seed(7)
for r in random.sample(rows,12):
    print('\nrid=%s seq=%s 剥%d行' % (r[0],r[2],r[4]))
    print('  DEL:',' / '.join([x for x in r[5].split('\n') if isjunk(x)][:3])[:110])
    print('  新尾:',r[6].replace('\n',' / ')[-70:])
