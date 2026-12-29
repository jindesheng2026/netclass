# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
P = r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\苏科版\【专项练习】专题04 整式乘法压轴题.pdf'
doc = fitz.open(P)
print('总页', doc.page_count)
for pno in (50, 52):
    pix = doc[pno].get_pixmap(dpi=200)
    fn = os.path.join(OUT, 'q2127308_p%d_20261214.png' % (pno + 1))
    pix.save(fn)
    print('p%d -> %s' % (pno + 1, os.path.basename(fn)))
doc.close()
