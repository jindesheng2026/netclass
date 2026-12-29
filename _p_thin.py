# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image, ImageDraw
IMG=re.compile(r'【IMG:([^】]*)】')
items=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,rid,st in c.execute("select q.id,q.resource_id,q.stem from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.ext in ('.doc','.docx','.pdf')"):
        s=st or ''
        if re.sub(r'\s+','',IMG.sub('',s))!='': continue
        fns=IMG.findall(s)
        if not fns: continue
        p=r'E:\jin\netclass\data\media\%d\%s'%(rid,fns[0])
        if not os.path.exists(p): items.append((qid,p,'缺')); continue
        im=Image.open(p); w,h=im.size
        if min(w,h)<50 or max(w,h)/max(1,min(w,h))>5: items.append((qid,p,'%dx%d'%(w,h)))
print('细条+极小',len(items))
CW=330; CH=150; COLS=4
rows=(len(items)+COLS-1)//COLS
sheet=Image.new('RGB',(CW*COLS,(CH+20)*rows),'white')
d=ImageDraw.Draw(sheet)
for i,(qid,p,tag) in enumerate(items):
    r_,c_=divmod(i,COLS); x=c_*CW; y=r_*(CH+20)
    d.text((x+3,y+3),'q%d %s'%(qid,tag),fill=(200,0,0))
    if os.path.exists(p):
        im=Image.open(p).convert('RGB'); w,h=im.size
        k=min((CW-8)/w,(CH-8)/h)
        if k>1: k=min(k,3)
        sheet.paste(im.resize((int(w*k),int(h*k))),(x+3,y+18))
out=r'E:\jin\netclass\data\export\空题干_细条67_20261214.png'
sheet.save(out); print('保存',out,sheet.size)
