# -*- coding: utf-8 -*-
import os
from PIL import Image
import numpy as np
MED=r'E:\jin\netclass\data\media\27548'
for fn in ['p27548_p3_6.png','p27548_p3_7.png','p27548_p1_6.png']:
    im=Image.open(os.path.join(MED,fn)).convert('RGB'); w,h=im.size
    a=np.array(im)
    blue=((a[:,:,2]>120)&(a[:,:,0]<100)&(a[:,:,1]<150)).mean()
    dark=(a.mean(axis=2)<120).mean()
    print(fn,'w,h',w,h,'ratio',round(w/h,2),'blue',round(float(blue),3),'dark',round(float(dark),3))
