# -*- coding: utf-8 -*-
import sys, os
from PIL import Image, ImageDraw, ImageFont
F=r'C:\Windows\Fonts\msyh.ttc'
def font(sz):
    try: return ImageFont.truetype(F,sz)
    except: return ImageFont.load_default()

def fit(im, h=None, w=None):
    if h:
        r=h/float(im.height); return im.resize((max(1,int(im.width*r)), h), Image.LANCZOS)
    r=w/float(im.width); return im.resize((w, max(1,int(im.height*r))), Image.LANCZOS)

# 1706455 公式图
p1=Image.open(r'E:\jin\netclass\data\media\733852\p733852_058.png').convert('RGB')
old1=fit(p1, h=int(1.15*15))
new1=fit(p1, h=int(3.2*15))
# 1737078 材料图
p2=Image.open(r'E:\jin\netclass\data\media\735391\p735391_035.png').convert('RGB')
old2=fit(p2, h=240)
new2=fit(p2, w=760)

W=1180; PAD=16
h1=max(old1.height,new1.height)+70
h2=max(old2.height,new2.height)+70
H=h1+h2+60
canvas=Image.new('RGB',(W,H),(252,252,250))
d=ImageDraw.Draw(canvas)
f14=font(14); f16=font(16); f22=font(22)

y=8
d.text((PAD,y),'#1706455  图片小：公式图 2464×896',font=f16,fill=(30,30,30)); y+=26
d.text((PAD,y),'BEFORE  1.15em = %d×%d px'%(old1.width,old1.height),font=f14,fill=(200,60,60))
canvas.paste(old1,(PAD+60,y+40))
d.text((PAD+200,y),'AFTER  3.20em = %d×%d px'%(new1.width,new1.height),font=f14,fill=(30,120,60))
canvas.paste(new1,(PAD+300,y+20))

y+=h1
d.text((PAD,y),'#1737078  解析错误：教材原题整段截图 2488×1648',font=f16,fill=(30,30,30)); y+=26
d.text((PAD,y),'BEFORE  min(9em,240px) = %d 宽'%old2.width,font=f14,fill=(200,60,60))
canvas.paste(old2,(PAD+70,y+30))
d.text((PAD+470,y),'AFTER  760px 宽 = %d 宽'%new2.width,font=f14,fill=(30,120,60))
canvas.paste(new2,(PAD+470,y+10))

out=r'E:\jin\netclass\data\export\图片小两组_1706455_1737078_20261213.png'
canvas.save(out)
print(out, canvas.size)
