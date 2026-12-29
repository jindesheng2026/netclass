# -*- coding: utf-8 -*-
import pymupdf, re
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学轮复习讲练测\第08讲 图形的几何变化（讲练）.pdf'
d=pymupdf.open(p)
for i in range(0,20):
    t=d[i].get_text()
    if u'平移的距离' in t or (u'反比例' in t and u'菱形' in t):
        print('=== page',i+1)
        print(t)
        print('#####')
