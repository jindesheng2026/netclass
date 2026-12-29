# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
base=r'E:\jin\netclass\data\media\733108'
# (文件, 原标题px高, 改前显示高px, 改后60)
rows=[('p733108_099.png',512,28),('p733108_590.png',512,28),('p733108_591.png',704,38),('p733108_592.png',640,44),('p733108_593.png',640,44)]
H=60; W=760
cv=Image.new('RGB',(W, (H+26)*len(rows)+60),'white')
dr=ImageDraw.Draw(cv)
dr.text((10,8),'改前（按各图 wmf 外框换算，尺寸各不相同）   |   改后（D258 统一 60px）',fill=(0,0,0))
y=34
for fn,ph,before in rows:
    im=Image.open(os.path.join(base,fn)).convert('RGB')
    w=im.size[0]
    a=im.copy(); a=a.resize((int(w*before/float(ph)), before), Image.LANCZOS)
    b=im.resize((int(w*60/float(ph)), 60), Image.LANCZOS)
    # 限宽
    x=90
    if a.size[0]>300: a=a.resize((300,int(300*float(a.size[1])/a.size[0])),Image.LANCZOS)
    if b.size[0]>300: b=b.resize((300,int(300*float(b.size[1])/b.size[0])),Image.LANCZOS)
    dr.text((6,y+16),fn.split('_')[1].split('.')[0],fill=(120,120,120))
    cv.paste(a,(x, y+(60-a.size[1])//2))
    dr.rectangle([x-2,y+54,x+a.size[0]+2,y+66],outline=(220,120,120))
    cv.paste(b,(430, y+(60-b.size[1])//2))
    dr.rectangle([428,y+54,432+min(300,b.size[0]),y+66],outline=(120,200,120))
    dr.text((x,y+58),'%dpx'%before,fill=(180,0,0))
    dr.text((432,y+58),'60px / %dpx宽'%min(300,int(w*60/float(ph))),fill=(0,140,0))
    y+=H+26
p=r'E:\jin\netclass\data\export\1679135_五段图前后_20261214.png'; cv.save(p); print(p,cv.size)
