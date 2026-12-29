# -*- coding: utf-8 -*-
import sys, re, csv, collections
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
    if ops>=2: return 'A2'
    if ops==1 and DD.search(st) and len(CT.findall(st))<12 and not LET.search(st): return 'A1'
    if DD.search(st) and L<40 and len(CT.findall(st))<12: return 'B'
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.grade from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[(r,tag(r[4])) for r in rows if tag(r[4])]
def cl(s,n):
    s=(s or '').replace('\n',' ')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
p=r'E:\jin\netclass\data\export\公式空位_待出池清单_20261213.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','判据','题干','答案','卷名','年级'])
    for r,t in hit: w.writerow([r[0],r[1],r[2],r[3],t,cl(r[4],150),cl(r[5],80),cl(r[6],70),cl(r[7],10)])
print('清单',len(hit),'条 ->',p)
print(dict(collections.Counter(h[1] for h in hit)))
print('涉及卷数',len(set(h[0][1] for h in hit)))
