# -*- coding: utf-8 -*-
import sys, re, csv, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
KW=re.compile(u'(如图|图示|下图|图中|见图|右图|左图|上图)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.images,q.analysis,q.has_answer,r.subject,r.ext from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
A=[];B=[]
for qid,rid,seq,st,im,al,ha,subj,ext in rows:
    st=st or ''
    if not KW.search(st): continue
    if u'【IMG' in st: continue
    im=im or ''
    has_img = im not in ('','[]','null')
    if has_img: A.append((qid,rid,seq,st,im,subj,ext,ha))
    elif u'【IMG' in (al or ''): B.append((qid,rid,seq,st,im,subj,ext,ha))
print('A',len(A),'B',len(B),'合计',len(A)+len(B))
print('A 学科',collections.Counter(x[5] for x in A).most_common(6))
print('B 学科',collections.Counter(x[5] for x in B).most_common(6))
random.seed(7)
print('--- A 抽6 ---')
for x in random.sample(A,6): print('qid=%s rid=%s | %s'%(x[0],x[1],(x[3] or '').replace('\n',' ')[:75]),'| imgs=',(x[4] or '')[:60])
print('--- B 抽6 ---')
for x in random.sample(B,6): print('qid=%s rid=%s | %s'%(x[0],x[1],(x[3] or '').replace('\n',' ')[:75]))
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
p=r'data\export\题干如图无图引用_出池清单_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','resource_id','seq','档','subject','ext','has_answer','题干'])
    for x in A: w.writerow([x[0],x[1],x[2],'A',x[5],x[6],x[7],clean(x[3])])
    for x in B: w.writerow([x[0],x[1],x[2],'B',x[5],x[6],x[7],clean(x[3])])
print('清单',p,len(A)+len(B))
