# -*- coding: utf-8 -*-
import os
from PIL import Image
import numpy as np
MED=r'E:\jin\netclass\data\media\27548'
for n in ['p18_1','p18_2','p18_3','p18_4','p18_5','p18_6','p4_4','p2_4','p3_6']:
    fn=f'p27548_{n}.png'; p=os.path.join(MED,fn)
    if not os.path.exists(p): print(n,'缺'); continue
    im=Image.open(p).convert('RGB'); w,h=im.size; a=np.array(im)
    blue=((a[:,:,2]>120)&(a[:,:,0]<100)&(a[:,:,1]<150)).mean()
    dark=(a.mean(axis=2)<120).mean()
    print(n,'wh',w,h,'ratio',round(w/h,2),'blue',round(float(blue),3),'dark',round(float(dark),3))
