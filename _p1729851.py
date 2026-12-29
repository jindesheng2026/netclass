# -*- coding: utf-8 -*-
import docx
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\06 实数\06-实数-重难点题型.docx'
d=docx.Document(p)
n=0
for i,pa in enumerate(d.paragraphs):
    t=pa.text
    if u'无理数的个数' in t or u'实数的分类' in t:
        print('[%d] %r' % (i,t))
        n+=1
        if n>8: break
