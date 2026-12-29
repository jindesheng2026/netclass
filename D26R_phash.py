# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, hashlib, struct, collections, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
# 两个占位字节 md5
sample=[(11932,'p11932_003.png'),(11932,'p11932_004.png'),(12566,'p12566_008.png')]
for rid,f in sample:
    b=open(os.path.join(MED,str(rid),f),'rb').read()
    print(f,len(b),hashlib.md5(b).hexdigest())
# 全库扫 6x6 / <=8px 占位总数（抽样 media 目录规模）
dirs=[d for d in os.listdir(MED) if os.path.isdir(os.path.join(MED,d))]
print("media rid 目录",len(dirs))
