# -*- coding: utf-8 -*-
import pymupdf
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\浙教版\【浙教】八上数学专项练习-新版\第3章 一元一次不等式（易错题）.pdf'
d=pymupdf.open(p)
print('pages',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'药品' in t:
        print('=== page',i+1,'===')
        print(t[:1400])
        print('^^^^')
