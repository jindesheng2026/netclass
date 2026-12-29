# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
LAB=[u'A．',u'B．',u'C．',u'D．']
IMG=re.compile(u'\u3010IMG:([^\]\s]+)\u3011')
def labpos(s):
    ps=[s.find(l) for l in LAB]
    return ps
hits=[]; n_empty=0; n_part=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.stem,q.answer,q.qtype,r.name
        from questions q join resources r on r.id=q.resource_id
        where q.pickable=1 and q.stem like '%【IMG:%'
          and q.stem like '%A．%' and q.stem like '%D．%'
          and q.answer in ('A','B','C','D')""").fetchall()
print('初筛', len(rows))
for r in rows:
    s=r[3]
    ps=labpos(s)
    if min(ps)<0 or not (ps[0]<ps[1]<ps[2]<ps[3]): continue
    # 标签之间内容长度
    segs=[s[ps[0]+2:ps[1]], s[ps[1]+2:ps[2]], s[ps[2]+2:ps[3]], s[ps[3]+2:]]
    empty=sum(1 for x in segs if len(IMG.sub('',x).strip())<3 and IMG.search(x) is None)
    ins=[len(IMG.findall(x)) for x in segs]
    front=len(IMG.findall(s[:ps[0]]))
    tot=sum(ins)
    if empty==4 and front>=1:
        n_empty+=1
        hits.append((r[0],r[1],r[4],front,tot,r[6],s[:90].replace(chr(10),'~')))
    elif empty>=1:
        n_part+=1
print('A-D 全空标签且图堆在标签前:', n_empty)
print('部分选项无内容(含图):', n_part)
with open(r'E:\jin\netclass\data\export\选项图标签全空_候选_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题号','卷ID','答案','图数','选项内图数','卷名','题干前90字'])
    for h in hits: w.writerow(h)
print('写出', len(hits))
for h in hits[:12]: print(h)
