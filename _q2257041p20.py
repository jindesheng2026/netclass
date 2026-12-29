# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\北京版\6.1 整式的加减（分层练习）.pdf'
doc = fitz.open(p)
for pno in (19, 22, 27):
    print('=== p%d ===' % (pno + 1))
    t = doc[pno].get_text()
    print(t[:1200])
    print()
doc.close()
