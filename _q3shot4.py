# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

doc = fitz.open(r'E:\jin\netclass\data\tmp_2103216.pdf')
pg = doc[7]
print('page rect', pg.rect)
# 全宽细条，三段：A / B / C / D
for tag, x0, x1 in (('AB', 100, 290), ('CD', 290, 500)):
    clip = fitz.Rect(x0, 210, x1, 265)
    pix = pg.get_pixmap(dpi=500, clip=clip)
    f = r'E:\jin\netclass\data\export\q2103216_%s500_20261214.png' % tag
    pix.save(f)
    print(tag, f, pix.width, pix.height)
doc.close()
