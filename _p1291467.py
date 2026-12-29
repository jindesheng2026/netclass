# -*- coding: utf-8 -*-
import pymupdf
p=r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2020-2021学年广东省深圳实验学校中学部八年级（下）期中数学试卷.pdf'
d=pymupdf.open(p)
print('pages',len(d))
for i in (13,14,15):
    if i<len(d):
        print('=== page',i+1,'===')
        print(d[i].get_text()[:900])
