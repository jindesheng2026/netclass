# -*- coding: utf-8 -*-
import os, sys
from PIL import Image, ImageDraw
media=r'E:\jin\netclass\data\media\16645'
names=['p16645_062.png','p16645_063.png','p16645_064.png','p16645_065.png','p16645_066.png','p16645_067.png','p16645_068.png']
imgs=[]
for n in names:
    p=os.path.join(media,n)
    if not os.path.exists(p): print('缺',n); continue
    im=Image.open(p).convert('RGB'); print(n, im.size); imgs.append((n,im))
W=max(i.size[0] for _,i in imgs)+10
H=sum(i.size[1]+26 for _,i in imgs)+10
canvas=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(canvas)
y=6
for n,im in imgs:
    d.text((5,y),n,fill='red'); y+=20
    canvas.paste(im,(5,y)); y+=im.size[1]+6
out=r'E:\jin\netclass\data\export\1253397_图对照_20261213.png'
canvas.save(out); print('拼图',out,canvas.size)
