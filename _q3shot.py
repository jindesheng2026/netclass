# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

# 2103216 p8 第1题选项区放大
doc = fitz.open(r'E:\jin\netclass\data\tmp_2103216.pdf')
pg = doc[7]
r = pg.search_for(u'﹣9')
print('A 位置', r)
# 取第1题整块：从"1．（3 分）"到"【分析】"
hits = pg.search_for(u'计算')
print('计算', hits)
a9 = pg.search_for(u'-9')
print('-9', a9)
if a9:
    y = a9[0].y0
    clip = fitz.Rect(60, y - 8, pg.rect.width - 40, y + 40)
    pix = pg.get_pixmap(dpi=420, clip=clip)
    f = r'E:\jin\netclass\data\export\q2103216_opt420_20261214.png'
    pix.save(f)
    print('saved', f, pix.width, pix.height)
doc.close()

# 2122268 p5 整页
doc = fitz.open(r'E:\jin\netclass\data\tmp_2122268.pdf')
for pno in (4, 5):
    pg = doc[pno]
    pix = pg.get_pixmap(dpi=150)
    f = r'E:\jin\netclass\data\export\q2122268_p%d_20261214.png' % (pno + 1)
    pix.save(f)
    print('saved', f, pix.width, pix.height)
doc.close()
