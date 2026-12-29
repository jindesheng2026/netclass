# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学专项练习-新版\第3章 一次方程（组）（8类题型突破）.pdf'
d=fitz.open(p)
keys=['2a+b','2024','ax-by','bx+ay','解相同','解相同']
for i,pg in enumerate(d):
    t=pg.get_text()
    if any(k in t for k in keys):
        print('--- p',i+1)
        for k in keys:
            if k in t: print('  hit',k)
d.close()
