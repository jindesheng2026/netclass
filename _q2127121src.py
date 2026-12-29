# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\湘教版\第4章 平面内的两条直线（7类题型突破）.pdf'
doc=fitz.open(p)
print('页数',len(doc))
for pno in (1,2):
    t=doc[pno].get_text()
    print('=== p%d ==='%(pno+1))
    print(t[:1200].replace(chr(10),'~'))
    print()
pg=doc[1]
pix=pg.get_pixmap(dpi=150)
pix.save(r'E:\jin\netclass\data\export\q2127121_p2_20261214.png')
print('saved p2', pix.width, pix.height)
doc.close()
