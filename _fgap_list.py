# -*- coding: utf-8 -*-
import sys, re, csv, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
R_OP_SP=re.compile(r'[0-9]\s+[−+\-+=×÷<>]\s+[0-9]')
R_DD=re.compile(r'[0-9]\s+[0-9]')
R_CT=re.compile(r'[\u4e00-\u9fa5]')
def tag(st):
    st=st or ''
    if '【IMG' in st or '竖式' in st: return None
    L=len(st.strip())
    if R_OP_SP.search(st): return 'A'
    if R_DD.search(st) and L<40 and len(R_CT.findall(st))<12: return 'B'
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.grade,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[(r,tag(r[4])) for r in rows if tag(r[4])]
print('收紧后命中',len(hit),dict(collections.Counter(h[1] for h in hit)))
p=r'E:\jin\netclass\data\export\公式空位_待出池清单_20261213.csv'
def cl(s,n):
    s=(s or '').replace('\n',' ')
    s=''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))
    return s[:n]
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','判据','题干','答案','卷名','年级'])
    for r,t in hit:
        w.writerow([r[0],r[1],r[2],r[3],t,cl(r[4],150),cl(r[5],80),cl(r[6],70),cl(r[7],10)])
print('CSV',p)
bs=[h for h in hit if h[1]=='B']
random.seed(9)
for i,(r,t) in enumerate(random.sample(bs,8),1):
    print('【B%d】qid=%s rid=%s'%(i,r[0],r[1]))
    print('  题:',cl(r[4],100)); print('  答:',cl(r[5],40))
