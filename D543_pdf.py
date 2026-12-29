# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北师大版\【北师】八上数学一课一练-新版\2.2 平方根与立方根（分层练习）.pdf'
print('exists',os.path.exists(p))
doc=fitz.open(p); print('页数',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if ('填入' in t and '集合' in t) or ('有理数' in t and '无理数' in t and '①' in t):
        print('=== 页',i,'==='); print(t[:1200])
