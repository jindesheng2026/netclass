# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np,glob,os
for rid in [51702,52087]:
    for tag in ['023','025']:
        p=rf'E:\jin\netclass\data\media\{rid}\p{rid}_{tag}.png'
        if not os.path.exists(p): print(rid,tag,'缺'); continue
        im=Image.open(p).convert('L'); a=np.array(im); h,w=a.shape
        top=a[:int(h*0.4),:]; dark=top<100; cols=np.where(dark.any(axis=0))[0]
        segs=[]
        if len(cols):
            st=cols[0];pv=cols[0]
            for x in cols[1:]:
                if x-pv>15: segs.append((st+pv)//2);st=x
                pv=x
            segs.append((st+pv)//2)
        print(rid,tag,'黑点x',segs)
