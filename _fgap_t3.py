# -*- coding: utf-8 -*-
import sys, re, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
OP=re.compile(r'[0-9]\s+[−+\-+=×÷<>]\s+[0-9]')
DD=re.compile(r'[0-9]\s+[0-9]')
CT=re.compile(r'[\u4e00-\u9fa5]')
LET=re.compile(r'[a-zA-Z]')
def tag(st):
    st=st or ''
    if '【IMG' in st or '竖式' in st: return None
    L=len(st.strip()); ops=len(OP.findall(st))
    if ops>=2: return 'A2'          # 两处以上裸数字夹运算符
    if ops==1 and DD.search(st) and len(CT.findall(st))<12 and not LET.search(st): return 'A1'
    if DD.search(st) and L<40 and len(CT.findall(st))<12: return 'B'
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[(r,tag(r[3])) for r in rows if tag(r[3])]
print('收紧2命中',len(hit),dict(collections.Counter(h[1] for h in hit)))
def cl(s,n):
    s=(s or '').replace('\n',' ')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
a2=[h for h in hit if h[1]=='A2']
random.seed(13)
for i,(r,t) in enumerate(random.sample(a2,10),1):
    print('【A2-%d】qid=%s rid=%s'%(i,r[0],r[1]))
    print('  题:',cl(r[3],100)); print('  答:',cl(r[4],40))
