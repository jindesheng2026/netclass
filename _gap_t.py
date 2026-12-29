# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
R_OP=re.compile(r'[0-9]\s*[−+\-+=×÷]\s*[0-9]')
R_CT=re.compile(r'[\u4e00-\u9fa5]')
R_SP=re.compile(r'\s[．，。；]|[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
def tag(st):
    st=st or ''
    ct=len(R_CT.findall(st)); L=len(st.strip())
    if R_OP.search(st) and ct<10: return 'A碎片公式'
    if L<=16 and R_SP.search(st) and '【IMG' not in st: return 'B极短含空位'
    if st.strip().startswith('的') or st.strip().startswith('是'): return 'C缺主语'
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[]
for r in rows:
    t=tag(r[4])
    if t: hit.append((r,t))
import collections
c2=collections.Counter(h[1] for h in hit)
print('命中',len(hit),dict(c2))
random.seed(11)
for i,(r,t) in enumerate(random.sample(hit,14),1):
    print('【%d】qid=%s rid=%s seq=%s %s [%s]'%(i,r[0],r[1],r[2],r[3],t))
    print('  题:',(r[4] or '').replace('\n',' ')[:110])
    print('  答:',(r[5] or '').replace('\n',' ')[:50])
