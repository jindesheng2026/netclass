# -*- coding: utf-8 -*-
import fitz,sys,os
ROOT=r'E:\jin\netclass'
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\人教版-新版\【人教】八下数学一课一练-新版\19.3 二次根式的加法与减法 第2课时（分层练习） (1).pdf"
doc=fitz.open(p)
print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '2m' in t or 'm²' in t or 'm−2' in t or '3−1' in t:
        print('=== 页',i,'===')
        print(t[:1200])
