# -*- coding: utf-8 -*-
import os,sys
from PIL import Image
import numpy as np
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
for rid,fn in [('737644','p737644_p1_1.png')]:
    p=os.path.join(ROOT,'data','media',rid,fn)
    print('存在',os.path.exists(p),p)
    if os.path.exists(p):
        im=Image.open(p); print('尺寸',im.size,'模式',im.mode,'字节',os.path.getsize(p))
        a=np.array(im.convert('RGB')); print('dark占比',round(float((a.mean(axis=2)<120).mean()),3))
