# -*- coding: utf-8 -*-
import sys, os, glob
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\湘教版\第4章 平面内的两条直线（7类题型突破）.pdf'
doc=fitz.open(p)
pg=doc[1]
imgs=pg.get_images(full=True)
print('p2 位图数:',len(imgs))
for i,im in enumerate(imgs):
    print('  xref%d %s %dx%d'%(im[0],im[7],im[2],im[3]))
d=pg.get_drawings()
print('drawings 数:',len(d))
# 例题2-1 区域 y 范围：从截图看 approx 1050~1150 (dpi150 => 1754高)。换算 pt: 页高 842?
print('page rect',pg.rect)
doc.close()
print()
md=r'E:\jin\netclass\data\media\739557'
fs=sorted(glob.glob(md+r'\p739557_p2_*'))
print('media 下 p2 图:',len(fs))
for f in fs: print('  ',os.path.basename(f), os.path.getsize(f))
