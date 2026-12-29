# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

doc = fitz.open(r'E:\jin\netclass\data\tmp_2103216.pdf')
pg = doc[7]
clip = fitz.Rect(110, 224, pg.rect.width - 90, 262)
pix = pg.get_pixmap(dpi=420, clip=clip)
f = r'E:\jin\netclass\data\export\q2103216_opt420_20261214.png'
pix.save(f)
print('saved', f, pix.width, pix.height)
doc.close()
