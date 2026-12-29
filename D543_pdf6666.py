# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\沪教版（上海试用本）\【沪教54】九上数学期中考试专题复习-新\【专项训练】专题01 相似三角形.pdf'
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if ('a+3c' in t or '3c' in t or 'b+3d' in t) or ('正数' in t and 'b' in t and 'd' in t and '2025' in t):
        print('=== 页',i,'==='); print(t[:1100])
