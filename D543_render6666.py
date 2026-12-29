# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\沪教版（上海试用本）\【沪教54】九上数学期中考试专题复习-新\【专项训练】专题01 相似三角形.pdf'
doc=fitz.open(p)
os.makedirs('scratch/D543',exist_ok=True)
for idx,tag in ((2,'6666_stu2'),(27,'6666_sol27')):
    pix=doc[idx].get_pixmap(dpi=220)
    out=os.path.join('scratch/D543',f'{tag}.png'); pix.save(out); print(out,pix.width,pix.height)
