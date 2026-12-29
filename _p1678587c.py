# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
import os
d=r'E:\jin\netclass\data\media\733102'
names=['242','243','244','245','246','247']
ims=[(n,Image.open(os.path.join(d,'p733102_%s.png'%n)).convert('RGB')) for n in names]
CW=760
rows=[]
for n,im in ims:
    w,h=im.size
    ims2=im.resize((CW,int(h*CW/w))) if w>CW else im
    rows.append((n,w,h,ims2))
H=sum(r[3].size[1]+26 for r in rows)
g=Image.new('RGB',(CW,H),(255,255,255)); dr=ImageDraw.Draw(g)
y=0
for n,w,h,im in rows:
    dr.text((2,y),'%s (%dx%d)'%(n,w,h),fill=(0,0,0))
    g.paste(im,(0,y+22)); y+=im.size[1]+26
p=r'E:\jin\netclass\data\export\1678587_CD解析图_20261214.png'
g.save(p); print(p,g.size)
