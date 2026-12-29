# -*- coding: utf-8 -*-
import sys, re, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
R_GAP = re.compile(r'[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
agg=collections.defaultdict(lambda:[0,0,0,0])
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.resource_id,q.stem,q.images from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=1").fetchall()
    infos={r[0]:(r[1],r[2],r[3]) for r in c.execute("select id,path,name,grade from resources where subject='数学'").fetchall()}
for rid,st,im in rows:
    st=st or ''
    a=agg[rid]; a[0]+=1; a[3]+=len(st)
    if R_GAP.search(st): a[1]+=1
    if im and im.strip() not in ('[]',''): a[2]+=1
bad=[]
for rid,a in agg.items():
    if a[0]<4: continue
    gr=a[1]/a[0]; ir=a[2]/a[0]
    if gr>=0.5 and ir<0.5: bad.append([rid,a[0],a[1],int(a[3]/a[0]),ir])
print('卷数',len(agg),'| 疑似整卷公式丢失:',len(bad),'| 题量',sum(b[1] for b in bad))
for b in bad[:8]: print('  rid=%s 题%s 空格题%s 均长%s 图比%.2f'%(b[0],b[1],b[2],b[3],b[4]))
p=r'E:\jin\netclass\data\export\公式丢失_整卷候选_20261213.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['rid','池内题','空格题','均题干长','有图题比','卷名','年级'])
    for b in bad:
        info=infos.get(b[0],('','',''))
        nm=''.join(ch for ch in (info[1] or '') if not (0xD800<=ord(ch)<=0xDFFF))
        w.writerow([b[0],b[1],b[2],b[3],round(b[4],2),nm,''.join(ch for ch in (info[2] or '') if not (0xD800<=ord(ch)<=0xDFFF))])
print('CSV:',p)
print('4卷在内:',[r in [b[0] for b in bad] for r in (741269,731670,739538,741489)])
