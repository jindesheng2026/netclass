# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\北京（数学）\【北京】七上数学一课一练-新版\1.3 相反数和绝对值（分层练习）.pdf'
doc=fitz.open(pdf)
for i,pg in enumerate(doc):
    t=pg.get_text().replace('\n',' ')
    if '1' in t and ('x-y' in t.replace(' ','') or 'x − y' in t or 'xy' in t or 'x y' in t):
        print('== page',i,'==',t[:260])
