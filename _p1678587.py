# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
import os
d=r'E:\jin\netclass\data\media\733102'
names=['023','024','025','026','027','028','029','030','031','235','236','237','238','242','243','244','245']
imgs=[Image.open(os.path.join(d,'p733102_%s.png'%n)).convert('RGB') for n in names]
CW=520
cell=[]
for n,im in zip(names,imgs):
    w,h=im.size
    im2=im.resize((CW,int(h*CW/w))) if w>CW else im
    cell.append((n,im2))
maxh=max(c[1].size[1] for c in cell)+28
grid=Image.new('RGB',(CW*5, maxh*4),(255,255,255))
dr=ImageDraw.Draw(grid)
for i,(n,im) in enumerate(cell):
    x=(i%5)*CW; y=(i//5)*maxh
    grid.paste(im,(x,y+24))
    dr.text((x+4,y+4),'%s  %dx%d'%(n,imgs[i].size[0],imgs[i].size[1]),fill=(0,0,0))
p=r'E:\jin\netclass\data\export\1678587_图目视_20261214.png'
grid.save(p)
print(p, grid.size)
