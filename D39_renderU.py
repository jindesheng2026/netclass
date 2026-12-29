# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
OUT=r'E:\jin\netclass\scratch\D39'
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学专项练习-新版\第3章 一次方程（组）（8类题型突破）.pdf'
d=fitz.open(p)
for pg in (18,23,24,25):
    pix=d[pg-1].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
    out=os.path.join(OUT,f'c731722_p{pg}.png'); pix.save(out); print(out)
d.close()
