# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw
pairs=[(730533,'p730533_p70_2.png'),(25104,'p25104_676.png'),(25104,'p25104_680.png')]
tiles=[]
Image.MAX_IMAGE_PIXELS=None
for rid,fn in pairs:
    p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
    im=Image.open(p).convert('RGB')
    w,h=im.size
    # 按 60px 高显示时的实际宽度 = 60*w/h
    dispw=int(60*w/float(h))
    im=im.resize((max(60,min(dispw,700)),60), Image.LANCZOS)
    tiles.append((im,'%s %dx%d -> %dpx'%(fn,w,h,dispw)))
W=max(t[0].size[0] for t in tiles)+20
H=sum(t[0].size[1]+34 for t in tiles)+20
cv=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(cv); y=8
for im,lab in tiles:
    dr.text((8,y),lab,fill=(150,0,0)); cv.paste(im,(8,y+16)); y+=im.size[1]+34
p=r'E:\jin\netclass\data\export\D258_抽样目视.png'; cv.save(p); print(p,cv.size)
