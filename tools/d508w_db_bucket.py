# -*- coding: utf-8 -*-
"""候选尺寸分桶：横幅/二维码，不解码 NCC，先统计"""
import csv, io, sys, os, time, collections
from PIL import Image
Image.MAX_IMAGE_PIXELS=400000000
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\_d508w_DB引用小图候选.csv',encoding='utf-8-sig')))[1:]
t0=time.time(); band=[]; qr=[]; n=0
for rid,fn,b in rows:
    p=os.path.join(MEDIA,rid,fn)
    n+=1
    try:
        with Image.open(p) as im: w,h=im.size
    except Exception: continue
    ar=w/h if h else 0
    if 3.6<=ar<=5.6 and h<=200 and 150<=w<=760 and w*h<=20_000_000: band.append((rid,fn,f'{w}x{h}',b))
    elif 0.8<=ar<=1.25 and 100<=w<=300 and 100<=h<=300 and w*h<=20_000_000: qr.append((rid,fn,f'{w}x{h}',b))
    if n%200000<10: print('进度',n,'横幅',len(band),'二维码',len(qr),'%.0fs'%(time.time()-t0),flush=True)
print('候选',n,'横幅桶',len(band),'二维码桶',len(qr),'%.0fs'%(time.time()-t0))
for name,data in (('band',band),('qr',qr)):
    with open(r'E:\jin\netclass\data\export\_d508w_DB引用_%s桶.csv'%name,'w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp); w.writerow(['rid','file','wh','bytes'])
        for r in sorted(data): w.writerow(r)
print('已落盘')
