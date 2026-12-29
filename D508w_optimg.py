# -*- coding: utf-8 -*-
import os,sys,hashlib
ROOT=r'E:\jin\netclass'
checks=[('742677','p742677_p1_11.png'),('742666','p742666_x1_4_469.png'),('27542','p27542_x2_12_179.png')]
for rid,fn in checks:
    for base in ('data/media','data/media_ads_removed'):
        p=os.path.join(ROOT,base,rid,fn)
        if os.path.exists(p):
            b=open(p,'rb').read(); print(rid,fn,base,'字节',len(b),'md5',hashlib.md5(b).hexdigest()[:10]); break
    else: print(rid,fn,'两目录均不在盘')
