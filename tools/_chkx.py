import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
X1=re.compile(r'(?<![0-9A-Za-z_])([a-z])([23])(?![0-9A-Za-z_])')
from collections import Counter
cnt=Counter(); samp={}
rows=c.execute("select q.id,q.stem,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject in ('数学','物理') and q.qtype in ('solve','fill','choice') and length(coalesce(q.stem,''))>0")
tot=0
for qid,s,sub in rows:
    if '^' in (s or ''): continue
    for m in X1.finditer(s or ''):
        tot+=1
        k=m.group(0)
        cnt[k]+=1
        if k not in samp:
            samp[k]=(qid,(s or '')[max(0,m.start()-25):m.end()+25])
print("X1 命中总数:",tot)
for k,v in cnt.most_common(20):
    print("  %-4s %6d  #%d %r"%(k,v,samp[k][0],samp[k][1]))
