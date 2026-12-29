# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学一课一练-新版\1.4.1 有理数的加法（分层练习）.pdf'
doc=fitz.open(pdf)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '小虫' in t or '来回爬行' in t:
        print('==== page',i,'====')
        print(t[:1600])
