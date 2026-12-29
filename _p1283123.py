# -*- coding: utf-8 -*-
import pymupdf
path=r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2022-2023学年深圳市南山实验教育集团8上期中数学试卷+答案.pdf'
d=pymupdf.open(path)
pg=d[2]
# 裁 12 题区域（上半页）
r=pg.rect
clip=pymupdf.Rect(r.x0, r.y0+70, r.x1, r.y0+230)
pm=pg.get_pixmap(dpi=200, clip=clip)
p=r'E:\jin\netclass\data\export\1283123_原卷p3.png'
pm.save(p); print(p, pm.width, pm.height)
d.close()
