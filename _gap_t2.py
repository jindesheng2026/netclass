# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
R_OP_SP=re.compile(r'[0-9]\s+[−+\-+=×÷<>]\s+[0-9]')
R_DD=re.compile(r'[0-9]\s+[0-9]')
R_CT=re.compile(r'[\u4e00-\u9fa5]')
def tag(st):
    st=st or ''
    if '【IMG' in st: return None
    L=len(st.strip())
    if R_OP_SP.search(st): return 'A裸数字夹运算符'
    if R_DD.search(st) and L<40 and len(R_CT.findall(st))<12: return 'B裸数字相邻'
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[(r,tag(r[4])) for r in rows if tag(r[4])]
import collections
print('命中',len(hit),dict(collections.Counter(h[1] for h in hit)))
random.seed(5)
for i,(r,t) in enumerate(random.sample(hit,14),1):
    print('【%d】qid=%s rid=%s seq=%s [%s]'%(i,r[0],r[1],r[2],t))
    print('  题:',(r[4] or '').replace('\n',' ')[:110])
    print('  答:',(r[5] or '').replace('\n',' ')[:50])
