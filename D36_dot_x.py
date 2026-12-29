# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
for tag,p in [('023',r'E:\jin\netclass\data\media\51843\p51843_023.png'),
              ('025',r'E:\jin\netclass\data\media\51843\p51843_025.png')]:
    im=Image.open(p).convert('L'); a=np.array(im); h,w=a.shape
    top=a[:int(h*0.4),:]
    dark=top<100
    cols=np.where(dark.any(axis=0))[0]
    # 分段连续黑点列
    segs=[]
    if len(cols):
        start=cols[0]; prev=cols[0]
        for x in cols[1:]:
            if x-prev>15: segs.append((start,prev)); start=x
            prev=x
        segs.append((start,prev))
    print(tag,'w',w,'黑点段(x中心):',[ (s+e)//2 for s,e in segs])
    # 底部数字列投影: 找数字 x 分段(0.55h以下)
    bot=a[int(h*0.55):,:]
    db=bot<100; cb=np.where(db.any(axis=0))[0]
    dseg=[]
    if len(cb):
        st=cb[0]; pv=cb[0]
        for x in cb[1:]:
            if x-pv>25: dseg.append((st,pv)); st=x
            pv=x
        dseg.append((st,pv))
    print('   数字段(x中心):',[(s+e)//2 for s,e in dseg])
