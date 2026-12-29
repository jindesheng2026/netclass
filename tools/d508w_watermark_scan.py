# -*- coding: utf-8 -*-
"""D508W 跃哥数学水印全库定位：体积桶预筛 + md5 精确命中四簇"""
import os, io, sys, hashlib, time, csv, collections
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
OUT=r'E:\jin\netclass\data\export\_d508w_水印全库_md5命中_20261218.csv'
CLUSTER={
 'cd38dda4f485ad16591c8827074dd418':('band_g','332x71',44634),
 '8f2cc2c36d9f5998ffd6c4e28b305da0':('band_p','585x125',128219),
 'b6697d4792558b137f93ef6805b0c51b':('qr_g','142x141',31907),
 '3a1f52730f78b6f8bb2ae4231db8f783':('qr_p','250x249',91402),
}
SZ2CL={44634:'band_g',128219:'band_p',31907:'qr_g',91402:'qr_p'}
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<16),b''): h.update(b)
    return h.hexdigest()
t0=time.time(); npng=0; szhit=0; md5hit=[]; size_miss=collections.Counter(); by_rid=collections.Counter()
for root,dirs,files in os.walk(MEDIA):
    for f in files:
        if not f.lower().endswith('.png'): continue
        p=os.path.join(root,f)
        try: s=os.path.getsize(p)
        except OSError: continue
        npng+=1
        if s not in SZ2CL: continue
        szhit+=1
        try: h=md5(p)
        except OSError: continue
        rid=os.path.basename(root)
        if h in CLUSTER:
            cl,wh,_=CLUSTER[h]
            md5hit.append((rid,f,cl,wh,s,h))
            by_rid[rid]+=1
        else:
            size_miss[SZ2CL[s]]+=1
    if npng % 500000 < 100:
        print('进度 png=%d 体积桶=%d md5命中=%d %.0fs'%(npng,szhit,len(md5hit),time.time()-t0),flush=True)
print('=== 全库 png',npng,'体积桶命中',szhit,'md5命中',len(md5hit),'耗时%.0fs'%(time.time()-t0))
print('体积桶内 md5 不符(待NCC兜底)',dict(size_miss))
print('命中卷数',len(by_rid),'命中卷 top',by_rid.most_common(10))
clcnt=collections.Counter(x[2] for x in md5hit)
print('分簇',dict(clcnt))
with open(OUT,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','cluster','size_wh','bytes','md5'])
    for x in sorted(md5hit): w.writerow(x)
print('清单',OUT)
