# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

# 2138581 p1 第3题
doc = fitz.open(r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\湘教版\6.2 统计图（分层练习）.pdf')
pg = doc[0]
pix = pg.get_pixmap(dpi=150)
f = r'E:\jin\netclass\data\export\q2138581_p1_20261214.png'
pix.save(f); print('saved', f, pix.width, pix.height)
hit = pg.search_for(u'课外兴趣小组')
print('hit', hit)
if hit:
    y = hit[0].y0
    clip = fitz.Rect(40, max(0, y - 30), pg.rect.width - 20, min(pg.rect.height, y + 110))
    p2 = pg.get_pixmap(dpi=260, clip=clip)
    f2 = r'E:\jin\netclass\data\export\q2138581_tbl_20261214.png'
    p2.save(f2); print('saved', f2, p2.width, p2.height)
doc.close()

# 1843501 p3 第18题
doc = fitz.open(r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\冀教（数学）\【冀教】七上数学单元检测-新版\第1章 有理数（综合测试）.pdf')
pg = doc[2]
pix = pg.get_pixmap(dpi=150)
f = r'E:\jin\netclass\data\export\q1843501_p3_20261214.png'
pix.save(f); print('saved', f, pix.width, pix.height)
hit = pg.search_for(u'车床')
print('hit', hit)
if hit:
    y = hit[0].y0
    clip = fitz.Rect(40, max(0, y - 30), pg.rect.width - 20, min(pg.rect.height, y + 120))
    p2 = pg.get_pixmap(dpi=260, clip=clip)
    f2 = r'E:\jin\netclass\data\export\q1843501_tbl_20261214.png'
    p2.save(f2); print('saved', f2, p2.width, p2.height)
doc.close()
