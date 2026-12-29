# -*- coding: utf-8 -*-
import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北京版\【北京】八上数学一课一练-新版\13.3 求简单随机事件发生的可能性的大小（分层练习）.pdf"
doc=fitz.open(p)
print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '积木' in t or '灰色' in t or '小怡' in t:
        print('=== 页',i,'===')
        print(t[:900])
