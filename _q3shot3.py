# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

doc = fitz.open(r'E:\jin\netclass\data\tmp_2103216.pdf')
pg = doc[7]
# B/C 单独裁剪，含分子
for tag, x0, x1 in (('B', 480, 620), ('C', 1020, 1160)):
    clip = fitz.Rect(x0, 205, x1, 270)
    pix = pg.get_pixmap(dpi=500, clip=clip)
    f = r'E:\jin\netclass\data\export\q2103216_%s500_20261214.png' % tag
    pix.save(f)
    print(tag, f, pix.width, pix.height)
doc.close()
