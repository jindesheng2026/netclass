# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
F=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 15)
base=r'E:\jin\netclass\data\media\733108'
rows=[('p733108_099.png',512,28),('p733108_590.png',512,28),('p733108_591.png',704,38),('p733108_592.png',640,44),('p733108_593.png',640,44)]
H=64; W=790
cv=Image.new('RGB',(W,(H+28)*len(rows)+66),'white')
dr=ImageDraw.Draw(cv)
dr.text((10,8),u'改前：各段按 wmf 外框换算，尺寸各不相同        改后：D258 统一 60px 高',fill=(0,0,0),font=F)
y=40
for fn,ph,before in rows:
    im=Image.open(os.path.join(base,fn)).convert('RGB'); w=im.size[0]
    a=im.resize((int(w*before/float(ph)), before), Image.LANCZOS)
    b=im.resize((int(w*60/float(ph)), 60), Image.LANCZOS)
    if a.size[0]>300: a=a.resize((300,int(300*float(a.size[1])/a.size[0])),Image.LANCZOS)
    if b.size[0]>300: b=b.resize((300,int(300*float(b.size[1])/b.size[0])),Image.LANCZOS)
    dr.text((6,y+22),fn.split('_')[1].split('.')[0],fill=(130,130,130),font=F)
    cv.paste(a,(80,y+(60-a.size[1])//2))
    cv.paste(b,(470,y+(60-b.size[1])//2))
    dr.text((80,y+62),'%dpx'%before,fill=(190,0,0),font=F)
    dr.text((470,y+62),'60px  → %dpx 宽'%int(w*60/float(ph)),fill=(0,140,0),font=F)
    y+=H+28
p=r'E:\jin\netclass\data\export\1679135_五段图前后_20261214.png'; cv.save(p); print(p,cv.size)
