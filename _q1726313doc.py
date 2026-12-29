# -*- coding: utf-8 -*-
import sys, docx
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\03 一元一次方程\03-从算式到方程-十大题型.docx'
d=docx.Document(p)
for i,pa in enumerate(d.paragraphs):
    t=pa.text
    if '4m' in t or '比较' in t and 'n' in t:
        print('--- para',i)
        print(t)
        for k in range(i+1,min(i+8,len(d.paragraphs))):
            print('  +%d %s'%(k-i,d.paragraphs[k].text[:160]))
        print()
