# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\1.6.1 有理数的加法法则（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[11]
pix=pg.get_pixmap(dpi=300); pix.save(os.path.join(ROOT,'scratch','D39','hs_p11.png'))
# 学生版对应页
for i,sp in enumerate(doc[:6]):
    t=sp.get_text()
    if '3' in t and '4' in t and ('a' in t and 'b' in t) and ('0' in t):
        print('学生版 page',i)
