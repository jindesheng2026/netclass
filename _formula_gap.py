# -*- coding: utf-8 -*-
import sys, re, random, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
R_SOLO = re.compile(r'(?<![0-9A-Za-z])[0-9](?![0-9A-Za-z])')
R_GAP  = re.compile(r'[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
print('数学池内题:',len(rows))
import collections
why=collections.Counter(); hit=[]
for qid,rid,seq,qt,st,ans,path in rows:
    st=st or ''
    solo=len(R_SOLO.findall(st))
    gap=len(R_GAP.findall(st))
    L=len(st.strip())
    tag=None
    if solo>=3: tag='孤立数字≥3'
    elif L<=14 and (' ' in st or '　' in st): tag='短题干含空格'
    elif gap>=2: tag='中文间空格≥2'
    if tag: why[tag]+=1; hit.append((qid,rid,seq,qt,st,ans,path,tag))
print('命中:',sum(why.values()))
for k,v in why.most_common(): print('  %6d %s'%(v,k))
random.seed(1)
for i,h in enumerate(random.sample(hit,min(12,len(hit))),1):
    print('【%d】qid=%s rid=%s seq=%s %s [%s]'%(i,h[0],h[1],h[2],h[3],h[7]))
    print('  题:',(h[4] or '').replace('\n',' ')[:120])
    print('  答:',(h[5] or '').replace('\n',' ')[:60])
    print('  卷:',(h[6] or '')[-60:])
with open(r'E:\jin\netclass\data\export\公式空位_全库扫描_20261213.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','判据','题干','答案','卷'])
    for h in hit:
        s=(h[4] or '')
        s=''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))
        w.writerow([h[0],h[1],h[2],h[3],h[7],s[:200],(h[5] or '')[:120].replace('\n',' '),(h[6] or '')[-70:]])
print('CSV ok')
