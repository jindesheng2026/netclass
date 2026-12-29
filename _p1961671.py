# -*- coding: utf-8 -*-
import pymupdf
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\华师版-新版\【华师】八下数学单元检测-新版\第15章 分式（基础卷）.pdf'
d=pymupdf.open(p)
print('pages',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'分式' in t and u'值为0' in t.replace(' ',''):
        print('=== page',i+1,'===')
        print(t[:800])
        break
