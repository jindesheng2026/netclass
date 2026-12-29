# -*- coding: utf-8 -*-
import os,sys
from PIL import Image
import numpy as np
ROOT=r'E:\jin\netclass'; MEDIA=os.path.join(ROOT,'data','media')
def red_ratio(p):
    im=Image.open(p).convert('RGB'); a=np.asarray(im).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    red=(r>140)&(g<100)&(b<100)
    dark=(r<120)&(g<120)&(b<120)
    return red.mean(), dark.mean()
samples=[
 ('734506','p734506_p36_1.png','答案解析图'),
 ('734506','p734506_p37_1.png','解析续图'),
 ('736284','p736284_p1_1.png','答案图'),
 ('736284','p736284_p2_1.png','解析图'),
 ('734506','p734506_p36_3.png','题干双图'),
]
for rid,fn,tag in samples:
    p=os.path.join(MEDIA,rid,fn)
    if os.path.exists(p):
        rd,dk=red_ratio(p); print(f'{tag:10s} red={rd:.3f} dark={dk:.3f} {fn}')
    else: print('缺',fn)
db=None
