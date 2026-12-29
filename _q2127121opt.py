# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\湘教版\第4章 平面内的两条直线（7类题型突破）.pdf'
doc=fitz.open(p)
pg=doc[1]
r=pg.search_for(u'互为对顶角的是')
print('r',r)
y=r[0].y0 if r else 500
clip=fitz.Rect(60, y+10, 560, y+90)
pix=pg.get_pixmap(dpi=400, clip=clip)
pix.save(r'E:\jin\netclass\data\export\q2127121_opts_20261214.png')
print('saved',pix.width,pix.height)
doc.close()
