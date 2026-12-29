# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
from PIL import Image, ImageDraw, ImageFont
md=r'E:\jin\netclass\data\media\739557'
items=[(u'A．','p739557_p2_7.png'),(u'B．','p739557_p2_6.png'),(u'C．','p739557_p2_5.png'),(u'D．','p739557_p2_4.png')]
H=130
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',36)
ims=[]
for lab,fn in items:
    im=Image.open(os.path.join(md,fn)).convert('RGBA')
    w=int(im.width*H/im.height)
    im=im.resize((w,H),Image.LANCZOS)
    ims.append((lab,im))
gap=40
lw=max(font.getbbox(l)[2]-font.getbbox(l)[0] for l,_ in ims)+12
W=sum(lw+im.width+gap for _,im in ims)
canvas=Image.new('RGB',(W,H),'white')
d=ImageDraw.Draw(canvas)
x=0
for lab,im in ims:
    bb=font.getbbox(lab)
    d.text((x, (H-(bb[3]-bb[1]))//2-bb[1]), lab, font=font, fill='black')
    x+=lw
    canvas.paste(im,(x,0),im)
    x+=im.width+gap
canvas.save(r'E:\jin\netclass\data\media\739557\q2127121_opts.png')
print('ok',W,H)
