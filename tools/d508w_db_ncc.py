# -*- coding: utf-8 -*-
"""DB 引用桶内 NCC：9 卷外新增跃哥水印候选"""
import csv, io, sys, os, time
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
TPL={
 'band_g':(r'E:\jin\netclass\data\media\18331\g18331_p2_7.png',(32,8)),
 'band_p':(r'E:\jin\netclass\data\media\18331\p18331_p10_1.png',(32,8)),
 'qr_g':(r'E:\jin\netclass\data\media\18331\g18331_p10_42.png',(32,32)),
 'qr_p':(r'E:\jin\netclass\data\media\18331\p18331_p10_2.png',(32,32)),
}
def load(p,size):
    g=Image.open(p).convert('L').resize(size,Image.BILINEAR)
    x=np.array(g,float).ravel(); x-=x.mean(); return x
tpl={k:load(p,s) for k,(p,s) in TPL.items()}
def ncc(x,y):
    den=np.sqrt((x*x).sum()*(y*y).sum()); return float((x*y).sum()/den) if den else 0.0
hits=[]
for bucket,grp,size in (('band',['band_g','band_p'],(32,8)),('qr',['qr_g','qr_p'],(32,32))):
    rows=list(csv.reader(open(r'E:\jin\netclass\data\export\_d508w_DB引用_%s桶.csv'%bucket,encoding='utf-8-sig')))[1:]
    t0=time.time()
    for i,(rid,fn,wh,b) in enumerate(rows):
        p=os.path.join(MEDIA,rid,fn)
        try: x=load(p,size)
        except Exception: continue
        best=max(((ncc(x,tpl[k]),k) for k in grp),key=lambda z:z[0])
        if best[0]>=0.80: hits.append((rid,fn,wh,best[1],round(best[0],2)))
        if i%2000<10: print(bucket,i,'命中',len(hits),'%.0fs'%(time.time()-t0),flush=True)
print('=== 9卷外 NCC 新增命中',len(hits),'===')
for r in sorted(hits): print('  ',r)
with open(r'E:\jin\netclass\data\export\_d508w_DB引用_NCC新增.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','wh','cluster','ncc'])
    for r in sorted(hits): w.writerow(r)
