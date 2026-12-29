# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\2021-2022学年深圳市龙华区七下期中数学试卷及答案.pdf'
doc = fitz.open(p)
print('页数', len(doc))
for kw in (u'观察图形', u'下列说法正确的个数'):
    print(kw, [i + 1 for i in range(len(doc)) if kw in doc[i].get_text()])
doc.close()
