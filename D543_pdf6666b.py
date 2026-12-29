# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\沪教版（上海试用本）\【沪教54】九上数学期中考试专题复习-新\【专项训练】专题01 相似三角形.pdf'
doc=fitz.open(p)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if ('2025' in t and ('正数' in t or '比例' in t or 'a' in t)) or '自主招生' in t or '等比' in t or 'a+3c' in t.replace(' ',''):
        print('=== 页',i,'===')
        for line in t.split('\n'):
            if any(k in line for k in ('2025','正数','自主招生','3c','3d','a+3c','b+3d','比例性质','等比')):
                print('  ',line)
