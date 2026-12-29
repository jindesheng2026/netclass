# -*- coding: utf-8 -*-
import os,sys,numpy as np
from PIL import Image
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
p=r'data\media\737644\p737644_p1_1.png'
a=np.array(Image.open(p).convert('L')); h,w=a.shape
dark=(a<200).sum(axis=1); rows=dark>max(1,w*0.004)
segs=0; run=False
for v in rows:
    if v and not run: segs+=1; run=True
    elif not v: run=False
print('位图 w,h',w,h,'行segs',segs,'ink行占比',round(float(rows.mean()),3),'h/w',round(h/w,3))
# 1116 档条件: h<100 or (segs<=1 and ink<=0.8)
print('落1116(eq)条件:', (h<100) or (segs<=1 and rows.mean()<=0.8))
print('落1123(wide)条件: w>=600 and h/w<0.5 ->', w>=600 and h/w<0.5)
