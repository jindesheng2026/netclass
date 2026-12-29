# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image
IMG=re.compile(r'【IMG:([^】]*)】')
tot=0; small=0; thin=0; mono=0; ok=0
sm=[]; th=[]; mo=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.stem,r.ext from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.ext in ('.doc','.docx','.pdf')").fetchall()
for qid,rid,st,ext in rows:
    s=st or ''
    if re.sub(r'\s+','',IMG.sub('',s))!='': continue
    fns=IMG.findall(s)
    if not fns: continue
    tot+=1
    ps=[]
    for fn in fns:
        p=r'E:\jin\netclass\data\media\%d\%s'%(rid,fn)
        ps.append(p if os.path.exists(p) else None)
    if not all(ps): small+=1; sm.append((qid,rid,'缺图')); continue
    dims=[]; 
    for p in ps:
        im=Image.open(p).convert('L'); dims.append((im.size,im))
    w,h=dims[0][0]
    if min(w,h)<50: small+=1; sm.append((qid,rid,'%dx%d'%(w,h))); continue
    if max(w,h)/max(1,min(w,h))>5: thin+=1; th.append((qid,rid,'%dx%d'%(w,h))); continue
    g=dims[0][1]
    px=list(g.resize((40,40)).getdata())
    dark=sum(1 for v in px if v<128)/len(px)
    if dark<0.02 or dark>0.9: mono+=1; mo.append((qid,rid,'%dx%d dark%.2f'%(w,h,dark))); continue
    ok+=1
print('空题干共',tot)
print(' 缺图/极小<50:',small,' 细条>5:1:',thin,' 单色(水印/损坏):',mono,' 其余(疑图即题干):',ok)
print('--- 极小抽样 ---'); [print(' ',x) for x in sm[:8]]
print('--- 细条抽样 ---'); [print(' ',x) for x in th[:8]]
print('--- 单色抽样 ---'); [print(' ',x) for x in mo[:12]]
