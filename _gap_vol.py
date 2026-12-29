# -*- coding: utf-8 -*-
import sys, re, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
R_GAP = re.compile(r'[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
agg=collections.defaultdict(lambda:[0,0,0,0,0])  # n, gap,hassqrt,hasimg,sumlen
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.resource_id,q.stem,q.images,q.pickable from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=1").fetchall()
    infos={r[0]:(r[1],r[2]) for r in c.execute("select id,path,name from resources where subject='数学'").fetchall()}
for rid,st,im,pk in rows:
    st=st or ''
    a=agg[rid]; a[0]+=1; a[4]+=len(st)
    if R_GAP.search(st): a[1]+=1
    if '√' in st: a[2]+=1
    if im and im.strip() not in ('[]',''): a[3]+=1
bad=[]
for rid,a in agg.items():
    if a[0]<4: continue
    gr=a[1]/a[0]; sr=a[2]/a[0]; ir=a[3]/a[0]
    if gr>=0.5 and sr==0 and ir<0.5: bad.append((rid,a[0],a[1],a[4]/a[0],ir,sr))
print('卷数',len(agg),'| 疑似整卷公式丢失(空格≥50%且零√且图<50%):',len(bad))
bad.sort(key=lambda x:-x[2])
for b in bad[:10]: print('  rid=%s 题%s 空格题%s 均长%.0f 图比%.2f'%b)
print('这类卷总题量',sum(b[1] for b in bad))
