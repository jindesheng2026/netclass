# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\人教版\第4章 整式的加减（综合测试）_2.pdf'
doc=fitz.open(p)
out=r'E:\jin\netclass\data\export'
for pno,tag in ((1,'q18_p2'),(8,'q18_p9')):
    pg=doc[pno]
    # 裁到「18．」附近区域
    t=pg.get_text()
    i=t.find(u'先化简')
    if i<0: i=t.find(u'18')
    rects=pg.search_for(u'先化简')
    clip=None
    if rects:
        r=rects[0]
        clip=fitz.Rect(max(0,r.x0-60), max(0,r.y0-30), pg.rect.x1, min(pg.rect.y1, r.y1+180))
    pix=pg.get_pixmap(dpi=220, clip=clip)
    pix.save(out+r'\%s_20261214.png'%tag)
    print(tag, 'saved', pix.width, pix.height)
doc.close()
