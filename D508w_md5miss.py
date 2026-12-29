# -*- coding: utf-8 -*-
import os,hashlib,sys,time,collections
ROOT=r'E:\jin\netclass'; MEDIA=os.path.join(ROOT,'data','media')
CLUSTER_MD5={'8e985e79c7753a8ffdf80f39cf97cf1b','02da81f67b3e9ab2e44a02892b1053b2'}
SZ2CL={77477:'band',50408:'qr'}
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<16),b''): h.update(b)
    return h.hexdigest()
miss=[]
for root,dirs,files in os.walk(MEDIA):
    for f in files:
        if not f.lower().endswith('.png'): continue
        p=os.path.join(root,f)
        try: s=os.path.getsize(p)
        except OSError: continue
        if s not in SZ2CL: continue
        try: h=md5(p)
        except OSError: continue
        if h not in CLUSTER_MD5:
            miss.append((os.path.basename(root),f,SZ2CL[s],s,h))
print('体积桶不符',len(miss))
for x in sorted(miss): print(x)
