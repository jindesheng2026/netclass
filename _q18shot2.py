# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\人教版\第4 章 整式的加减（综合测试）_2.pdf'
doc=fitz.open(p)
pg=doc[12]
r=pg.search_for(u'18．')
print('rects',r)
if r:
    rr=r[0]
    clip=fitz.Rect(max(0,rr.x0-40), max(0,rr.y0-20), pg.rect.x1, min(pg.rect.y1, rr.y0+300))
    pix=pg.get_pixmap(dpi=240, clip=clip)
    path=r'E:\jin\netclass\data\export\q18_p13_20261214.png'
    pix.save(path); print('saved',pix.width,pix.height)
doc.close()
