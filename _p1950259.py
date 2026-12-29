# -*- coding: utf-8 -*-
import pymupdf
p1=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪科版\【沪科】八上数学一课一练-新版\13.1.1 三角形中边的关系（分层练习）.pdf'
d=pymupdf.open(p1)
print('pages',len(d))
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'写出图中所有三角形' in t:
        print('=== page',i+1,'===')
        print(t[:1200])
        print('---- END ----')
