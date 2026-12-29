# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

p = r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\沪教版（五四制）\第11讲 相交线与平行线 单元综合检测（重点）（解析版）_2.pdf'
doc = fitz.open(p)
pg = doc[1]
r = pg.search_for(u'下列说法错误的是')
print('rect', r)
y = r[0].y0
clip = fitz.Rect(60, y - 4, 560, y + 78)
pix = pg.get_pixmap(dpi=420, clip=clip)
f = r'E:\jin\netclass\data\export\q2131804_zoom_20261214.png'
pix.save(f)
print(f, pix.width, pix.height)
doc.close()
