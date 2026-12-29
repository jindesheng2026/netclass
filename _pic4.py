# -*- coding: utf-8 -*-
from PIL import Image
import os
files=[(r'E:\jin\netclass\data\media\733551\p733551_006.png','1696740_006'),
       (r'E:\jin\netclass\data\media\733852\p733852_036.png','1706434_036'),
       (r'E:\jin\netclass\data\media\733852\p733852_053.png','1706450_053'),
       (r'E:\jin\netclass\data\media\737228\p737228_020.png','1780250_020'),
       (r'E:\jin\netclass\data\media\737228\p737228_021.png','1780250_021'),
       (r'E:\jin\netclass\data\media\737228\p737228_022.png','1780250_022'),
       (r'E:\jin\netclass\data\media\737228\p737228_023.png','1780250_023')]
# 放大到统一高度展示
tiles=[]
for p,label in files:
    im=Image.open(p).convert('RGB')
    w,h=im.size
    scale=min(1.0, 120.0/h) if h>120 else 1.0
    # 小图放大 3 倍便于目视
    if w<200: im=im.resize((w*3,h*3), Image.NEAREST); w,h=im.size
    tiles.append((im,label,w,h))
W=max(t[2] for t in tiles)+20
H=sum(t[3]+42 for t in tiles)+20
canvas=Image.new('RGB',(W,H),'white')
y=10
from PIL import ImageDraw
d=ImageDraw.Draw(canvas)
for im,label,w,h in tiles:
    d.text((10,y),label+'  %dx%d'%(im.size),fill=(0,0,0))
    canvas.paste(im,(10,y+22))
    d.rectangle([9,y+21,11+w,y+23+h],outline=(200,200,200))
    y+=h+42
out=r'E:\jin\netclass\data\export\四题小图目视_20261214.png'
canvas.save(out)
print(out, canvas.size)
