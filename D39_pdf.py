# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.2 等式的基本性质（分层练习）.pdf'
doc=fitz.open(pdf)
print('pages',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '补全' in t or '等式性质' in t and '解方程过程' in t:
        print('==== page',i,'====')
        print(t[:1500])
