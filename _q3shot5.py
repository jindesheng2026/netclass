# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\2021-2022学年深圳市龙华区七下期中数学试卷及答案.pdf'
doc = fitz.open(p)
pg = doc[1]
hit = pg.search_for(u'下列说法正确的个数')
print('hit', hit)
if hit:
    y = hit[0].y0
    clip = fitz.Rect(40, max(0, y - 20), pg.rect.width - 20, min(pg.rect.height, y + 170))
    pix = pg.get_pixmap(dpi=220, clip=clip)
    f = r'E:\jin\netclass\data\export\q2108527_p2_q_20261214.png'
    pix.save(f)
    print('saved', f, pix.width, pix.height)
# 页内图位置
for img in pg.get_images(full=True):
    rects = pg.get_image_rects(img[0])
    for rc in rects:
        print('xref', img[0], 'w,h', img[2], img[3], 'rect', rc)
doc.close()
