# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\湘教版\第4章 平面内的两条直线（7类题型突破）.pdf'
doc=fitz.open(p)
pg=doc[1]
y0=578.5
imgs=sorted(pg.get_images(full=True), key=lambda im: im[0])
print('按 x 坐标排（y 接近 %0.1f 的）:'%y0)
rows=[]
for im in imgs:
    rs=pg.get_image_rects(im[0])
    for r in rs:
        if abs(r.y0-y0)<60 or abs(r.y1-y0)<60 or (r.y0>y0 and r.y0<y0+60):
            rows.append((r.x0, r.y0, r.x1, r.y1, im[0], im[7], im[2], im[3]))
rows.sort()
for r in rows:
    print('  x0=%6.1f y0=%6.1f w=%5.1f h=%5.1f xref=%d %s %dx%d'%(r[0],r[1],r[2]-r[0],r[3]-r[1],r[4],r[5],r[6],r[7]))
print()
print('全部位图位置:')
for im in imgs:
    for r in pg.get_image_rects(im[0]):
        print('  xref%d y0=%6.1f x0=%6.1f w=%5.1f h=%5.1f %s'%(im[0],r.y0,r.x0,r.x1-r.x0,r.y1-r.y0,im[7]))
doc.close()
