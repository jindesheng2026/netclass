# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\北京版\6.1 整式的加减（分层练习）.pdf'
doc = fitz.open(p)
pg = doc[7]
print('=== p8 ===')
print(pg.get_text())
pix = pg.get_pixmap(dpi=150)
pix.save(r'E:\jin\netclass\data\export\q2257041_p8_20261214.png')
print('saved', pix.width, pix.height)
doc.close()
