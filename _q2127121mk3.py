# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
from PIL import Image, ImageDraw, ImageFont
md=r'E:\jin\netclass\data\media\739557'
items=[(u'A．','p739557_p2_7.png'),(u'B．','p739557_p2_6.png'),(u'C．','p739557_p2_5.png'),(u'D．','p739557_p2_4.png')]
H=120
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',34)
lw=max(font.getbbox(l)[2]-font.getbbox(l)[0] for l,_ in items)+14
cells=[]
for lab,fn in items:
    im=Image.open(os.path.join(md,fn)).convert('RGBA')
    w=int(im.width*H/im.height)
    cells.append((lab,im.resize((w,H),Image.LANCZOS)))
colw=[lw+max(cells[0][1].width, cells[2][1].width), lw+max(cells[1][1].width, cells[3][1].width)]
pad=26
W=colw[0]+colw[1]+pad*3
Ht=H*2+pad*3
canvas=Image.new('RGB',(W,Ht),'white')
d=ImageDraw.Draw(canvas)
for k,(lab,im) in enumerate(cells):
    r,c=k//2,k%2
    x=pad+ (0 if c==0 else colw[0]+pad)
    y=pad+ r*(H+pad)
    bb=font.getbbox(lab)
    d.text((x,(H-(bb[3]-bb[1]))//2-bb[1]+y), lab, font=font, fill='black')
    canvas.paste(im,(x+lw,y),im)
canvas.save(r'E:\jin\netclass\data\media\739557\q2127121_opts.png')
print('ok',W,Ht, 'ratio %.3f'%(Ht/float(W)))
