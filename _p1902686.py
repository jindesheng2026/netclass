# -*- coding: utf-8 -*-
import sys, pymupdf
sys.path.insert(0,r'E:\jin\netclass')
import db
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学轮复习讲练测\第08讲 图形的几何变化（讲练）.pdf'
d=pymupdf.open(p)
print('页数',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'动态思维' in t or u'菱形' in t and u'反比例' in t:
        print('=== page',i+1)
        print(t[:1500])
        print('...')
        break
