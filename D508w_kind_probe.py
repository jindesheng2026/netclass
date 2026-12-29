# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import imgkind
from PIL import Image
import numpy as np
p=r'data\media\737644\p737644_p1_1.png'
print('kind=',imgkind.kind(p))
im=Image.open(p).convert('RGB'); w,h=im.size; print('size',w,h,'ratio',round(w/h,2))
g=im.convert('L'); gw=160
gg=g.resize((gw,max(1,int(h*gw/w))))
px=np.array(gg); ink=px<160
cols=ink.any(axis=0)
# 连续墨迹段
segs=0; prev=False
for v in cols:
    if v and not prev: segs+=1
    prev=v
rows=ink.any(axis=1)
rsegs=0; prev=False
for v in rows:
    if v and not prev: rsegs+=1
    prev=v
print('列墨迹段 segs=',segs,'行墨迹段=',rsegs,'dark=',round(float(ink.mean()),3))
