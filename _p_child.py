# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image, ImageDraw
IMG=re.compile(r'【IMG:([^】]*)】')
items=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,rid,st,nm,ext in c.execute("select q.id,q.resource_id,q.stem,r.name,r.ext from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.ext in ('.doc','.docx')"):
        if re.sub(r'\s+','',IMG.sub('',st or ''))!='': continue
        fns=IMG.findall(st or '')
        if len(fns)!=1: continue
        p=r'E:\jin\netclass\data\media\%d\%s'%(rid,fns[0])
        if os.path.exists(p): items.append((qid,p,len(fns)))
print('单图空题干',len(items))
import random; random.seed(7)
sel=items[:6]+items[-6:] if len(items)>12 else items
CW=440; CH=300
sheet=Image.new('RGB',(CW*3,(CH+26)*((len(sel)+2)//3)),'white')
d=ImageDraw.Draw(sheet)
for i,(qid,p,n) in enumerate(sel):
    r_,c_=divmod(i,3)
    x=c_*CW; y=r_*(CH+26)
    d.text((x+4,y+4),'q%d'%qid,fill=(200,0,0))
    im=Image.open(p).convert('RGB'); w,h=im.size
    k=min((CW-10)/w,(CH-10)/h)
    if k>1: k=min(k,2.5)
    sheet.paste(im.resize((int(w*k),int(h*k))),(x+4,y+22))
out=r'E:\jin\netclass\data\export\空题干_小学12_20261214.png'
sheet.save(out); print('保存',out,sheet.size)
