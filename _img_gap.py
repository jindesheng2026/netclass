# -*- coding: utf-8 -*-
import sys, re, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
FK=re.compile(r'如图|图所示|下图|图示|图中|见图|观察图')
IMG=re.compile(r'【IMG')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.analysis,q.images,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
A=[];B=[];C=[]
for qid,rid,seq,st,an,im,subj in rows:
    st=st or ''; an=an or ''
    if not FK.search(st): continue
    has_st=bool(IMG.search(st)); has_an=bool(IMG.search(an))
    has_im=bool(im and im.strip() not in ('[]',''))
    if has_st: C.append(qid)
    elif has_im: A.append((qid,rid,seq,st,im,subj))
    elif has_an: B.append((qid,rid,seq,st,an))
    else: continue
print('池内「如图」题: 题干有图 %d | 题干无图但images有 %d | 题干无图但解析有 %d'%(len(C),len(A),len(B)))
print('A 按学科:',collections.Counter(x[5] for x in A).most_common(6))
def cl(s,n):
    s=(s or '').replace('\n','⏎')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
random.seed(81)
for x in random.sample(A,8) if len(A)>=8 else A:
    print('--A qid=%s rid=%s | %s'%(x[0],x[1],cl(x[3],80)))
    print('     images:',cl(x[4],70))
