# -*- coding: utf-8 -*-
import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学一课一练-新版\19.1.3 立方根（分层练习）.pdf"
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '2.025' in t or '2025' in t:
        print('=== 页',i,'==='); print(t[:1200])
