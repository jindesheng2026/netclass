# -*- coding: utf-8 -*-
"""全库横幅桶 NCC 兜底：找 9 卷之外的跃哥横幅水印卷"""
import os, io, sys, hashlib, time, collections
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
TPL=r'E:\jin\netclass\data\media\18331\g18331_p2_7.png'
g=Image.open(TPL).convert('L').resize((32,8),Image.BILINEAR)
t=np.array(g,float).ravel(); t-=t.mean()
def ncc(x):
    den=np.sqrt((x*x).sum()*(t*t).sum()); return float((x*t).sum()/den) if den else 0.0
SCAN9={'18331','18344','18347','18349','18880','19806','19807','19808','19809'}
t0=time.time(); npng=0; band=0; hits=[]; rid_hits=collections.Counter()
for root,dirs,files in os.walk(MEDIA):
    rid=os.path.basename(root)
    for f in files:
        if not f.lower().endswith('.png'): continue
        p=os.path.join(root,f)
        try:
            with Image.open(p) as im: w,h=im.size
        except Exception: continue
        npng+=1
        ar=w/h if h else 0
        if not (3.6<=ar<=5.6 and h<=200 and 150<=w<=760): continue
        if w*h>20_000_000: continue  # 像素硬上限，跳过超大图
        band+=1
        try:
            g=Image.open(p).convert('L').resize((32,8),Image.BILINEAR)
            x=np.array(g,float).ravel(); x-=x.mean(); v=ncc(x)
        except Exception: continue
        if v>=0.80:
            hits.append((rid,f,f'{w}x{h}',round(v,3)))
            rid_hits[rid]+=1
    if npng%1000000<100:
        print('进度 png=%d 横幅桶=%d 命中=%d 卷=%d %.0fs'%(npng,band,len(hits),len(rid_hits),time.time()-t0),flush=True)
print('=== 全库 png',npng,'横幅桶',band,'NCC命中',len(hits),'卷',len(rid_hits),'%.0fs'%(time.time()-t0))
print('9卷外命中卷:',{r:c for r,c in rid_hits.items() if r not in SCAN9})
for r in hits:
    if r[0] not in SCAN9: print('  9卷外',r)
