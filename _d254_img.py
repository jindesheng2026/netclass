# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
F=r'C:\Windows\Fonts\msyh.ttc'
f22=ImageFont.truetype(F,22); f16=ImageFont.truetype(F,16)
src=Image.open(r'E:\jin\netclass\data\media\16645\p16645_062.png').convert('RGBA')
def row(w_h, text1, text2, img_h):
    scale=img_h/src.size[1]
    im=src.resize((max(1,int(src.size[0]*scale)), img_h), Image.LANCZOS)
    w1=ImageDraw.Draw(Image.new('RGB',(10,10))).textlength(text1, font=f22)
    w2=ImageDraw.Draw(Image.new('RGB',(10,10))).textlength(text2, font=f22)
    W=int(w1)+10+im.size[0]+10+int(w2)+20
    H=max(img_h+20, 60)
    c=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(c)
    d.text((10,(H-22)//2),text1,font=f22,fill='black')
    c.paste(im,(int(w1)+20,(H-img_h)//2),im)
    d.text((int(w1)+30+im.size[0],(H-22)//2),text2,font=f22,fill='black')
    return c
r1=row(240,'顶点C的坐标为（m，','），反比例函数',240)
r2=row(32,'顶点C的坐标为（m，','），反比例函数',32)
H=r1.size[1]+r2.size[1]+90; W=max(r1.size[0],r2.size[0])+20
c=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(c)
y=10
d.text((10,y),'BEFORE 公式图被当插图：240px 高（一个 3√3 顶满一行）',font=f16,fill='#c00'); y+=26
c.paste(r1,(10,y)); y+=r1.size[1]+20
d.text((10,y),'AFTER 按 wmf 外框换算：2.13em ≈ 32px，与正文同高',font=f16,fill='#080'); y+=26
c.paste(r2,(10,y))
out=r'E:\jin\netclass\data\export\1253397_公式图行高_前后_20261213.png'
c.save(out); print(out, c.size)
