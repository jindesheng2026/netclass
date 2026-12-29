# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\北京版\6.1 整式的加减（分层练习）.pdf'
doc = fitz.open(p)
for tag in (u'98．', u'97．', u'99．'):
    pages = [i + 1 for i in range(len(doc)) if tag in doc[i].get_text()]
    print(tag, '->', pages)
# 裁 p8
for pno in (7, 10, 11):
    pg = doc[pno]
    t = pg.get_text()
    if u'化简' in t or u'98' in t:
        print('p%d 含化简/98' % (pno + 1))
doc.close()
