# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
from PIL import Image
f=r'E:\jin\netclass\data\media\16588\p16588_x6_2_390.png'
print('图存在',os.path.exists(f))
if os.path.exists(f):
    im=Image.open(f); print('尺寸',im.size)
with db.db() as c:
    pth=c.execute('select path from resources where id=16588').fetchone()[0]
d=pymupdf.open(pth)
print('页数',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if '双曲线' in t and ('平移' in t or '交点' in t):
        print('=== page',i+1)
        print(t[:1500])
        break
