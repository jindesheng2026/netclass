# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image, ImageDraw
IMG=re.compile(r'【IMG:([^】]*)】')
items=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,rid,seq,st in c.execute("select q.id,q.resource_id,q.seq,q.stem from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.ext='.pdf'"):
        if re.sub(r'\s+','',IMG.sub('',st or ''))!='':
            continue
        fn=IMG.findall(st or '')[0]
        p=r'E:\jin\netclass\data\media\%d\%s'%(rid,fn)
        if os.path.exists(p): items.append((qid,p))
print('共',len(items))
CW=420; CH=340; COLS=3
ROWS=(len(items)+COLS-1)//COLS
sheet=Image.new('RGB',(CW*COLS,(CH+26)*ROWS),'white')
d=ImageDraw.Draw(sheet)
for i,(qid,p) in enumerate(items):
    r_,c_=divmod(i,COLS)
    x=c_*CW; y=r_*(CH+26)
    d.text((x+4,y+4),'q%d'%qid,fill=(200,0,0))
    im=Image.open(p).convert('RGB')
    w,h=im.size
    k=min((CW-10)/w,(CH-10)/h)
    if k>1: k=min(k,3)
    im2=im.resize((int(w*k),int(h*k)))
    sheet.paste(im2,(x+4,y+22))
out=r'E:\jin\netclass\data\export\空题干_PDF19_20261214.png'
sheet.save(out)
print('保存',out,sheet.size)
