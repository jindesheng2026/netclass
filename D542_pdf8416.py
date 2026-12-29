# -*- coding: utf-8 -*-
import fitz
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\浙教版-新版\【浙教】八下数学一课一练-新版\3.3 离差平方和与方差（分层练习）.pdf"
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '射击' in t or '方差' in t and '10' in t and '乙' in t:
        print('=== 页',i,'==='); print(t[:1500])
