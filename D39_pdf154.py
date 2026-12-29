# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\冀教（数学）\【冀教】七上数学一课一练-新版\3.4 代数式的值（分层练习）.pdf'
doc=fitz.open(pdf)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '3 或 7' in t or '3或7' in t or ('x - y' in t and '5' in t):
        print('== page',i,'=='); print(t[:800])
