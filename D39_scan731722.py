# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学专项练习-新版\第3章 一次方程（组）（8类题型突破）.pdf'
d=fitz.open(p)
print('PAGES',len(d))
keys=['一元一次方程','等式的性质','等式变形','下列方程中','下列各式']
for i,pg in enumerate(d):
    t=pg.get_text()
    hit=[k for k in keys if k in t]
    if hit: print(i+1,hit, t[:60].replace('\n',' '))
d.close()
