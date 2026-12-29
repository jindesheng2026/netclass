# -*- coding: utf-8 -*-
import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北师大版\【北师】八上数学一课一练-新版\2.2 平方根与立方根（分层练习）.pdf"
doc=fitz.open(p)
print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if 'xy' in t or '立方根' in t or '魔方' in t or '数轴' in t:
        print('=== 页',i,'===')
        print(t[:1400])
