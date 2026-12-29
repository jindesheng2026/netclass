# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
F=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15)
rows=[(733168,'p733168_082.png'),(733789,'p733789_026.png'),(733770,'p733770_047.png'),(733762,'p733762_071.png'),(733313,'p733313_061.png')]
W=760; H=96
cv=Image.new('RGB',(W,(H+18)*len(rows)+50),'white')
dr=ImageDraw.Draw(cv)
dr.text((10,8),u'改前：判成插图，撑到 280px 高          改后：D259 判为行内公式，1.6em≈24px',fill=(0,0,0),font=F)
y=36
for rid,fn in rows:
    p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
    im=Image.open(p).convert('RGB'); w,h=im.size
    a=im.resize((min(300,int(280*w/float(h))), 56), Image.LANCZOS)
    b=im.resize((max(30,int(24*w/float(h))), 24), Image.LANCZOS)
    dr.text((6,y+30),'%dx%d'%(w,h),fill=(150,150,150),font=F)
    cv.paste(a,(120, y+8))
    cv.paste(b,(470, y+22))
    dr.text((120,y+70),u'280px 高（≈整屏）',fill=(190,0,0),font=F)
    dr.text((470,y+70),u'24px 高，与正文同高',fill=(0,140,0),font=F)
    y+=H+18
p=r'E:\jin\netclass\data\export\图片太大_五题前后_20261214.png'; cv.save(p); print(p,cv.size)
