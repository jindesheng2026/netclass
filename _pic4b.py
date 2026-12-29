# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
CASES=[
 ('1696740', r'media\733551\p733551_006.png', '1696740', 14, 88),
 ('1706434', r'media\733852\p733852_036.png', '1706434', 18, 90),
 ('1706450', r'media\733852\p733852_053.png', '1706450', 18, 90),
 ('1780250', r'media\737228\p737228_020.png', '1780250', 13, 90),
]
rows=[]
for label,rel,_,hb,ha in CASES:
    im=Image.open(os.path.join(r'E:\jin\netclass\data',rel)).convert('RGB')
    w,h=im.size
    b=im.resize((max(1,int(round(w*hb/float(h)))) ,hb), Image.LANCZOS)
    a=im.resize((max(1,int(round(w*ha/float(h)))) ,ha), Image.LANCZOS)
    rows.append((label,im.size,b,a))
try:
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
except:
    font=ImageFont.load_default(); small=font
W=1250
H=40+sum(max(r[2].size[1],r[3].size[1])+70 for r in rows)
canvas=Image.new('RGB',(W,H),(250,250,250))
d=ImageDraw.Draw(canvas)
y=16
for label,orig,b,a in rows:
    d.text((16,y),'#%s  原图 %dx%d' % (label,orig[0],orig[1]), font=font, fill=(20,20,20))
    d.text((16,y+34),'改前 %.0fpx 高 → %dpx 宽' % (b.size[1]/1.0,b.size[0]), font=small, fill=(150,60,60))
    d.text((16,y+58),'改后 %dpx 高 → %dpx 宽' % (a.size[1],a.size[0]), font=small, fill=(30,110,60))
    canvas.paste(b,(300,y+20));
    d.rectangle([299,y+19,301+b.size[0],y+21+b.size[1]],outline=(200,120,120))
    canvas.paste(a,(700,y+20))
    d.rectangle([699,y+19,701+a.size[0],y+21+a.size[1]],outline=(120,180,140))
    # 若改后宽度超过 530，等比缩到 530 展示
    y+=max(b.size[1],a.size[1])+70
    d.line([12,y-14,W-40,y-14],fill=(210,210,210))
canvas=canvas.crop((0,0,W,y))
out=r'E:\jin\netclass\data\export\图片太小_四题前后_20261214.png'
canvas.save(out)
print(out, canvas.size)
