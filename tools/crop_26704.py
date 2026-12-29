# -*- coding: utf-8 -*-
r"""crop_26704.py —— 从原卷裁 3 张缺图"""
import os, sys
sys.stderr = open(os.devnull, 'w')
import fitz

PDF = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\3.龙岗区2020-2021学年第二学期期中联考八年级数学试题+答案_removed.pdf'
OUT = r'E:\jin\netclass\data\media\26704'
os.makedirs(OUT, exist_ok=True)

# (页码1基, 名称, clip(x0,y0,x1,y1) 单位 pt)
JOBS = [
    (1, 'fig_26704_q1a.png', (54, 304, 448, 377)),   # 交通标识 4 图 + ABCD 标注
    (1, 'fig_26704_q1b.png', (50, 572, 376, 665)),   # 数轴 4 图 + ABCD 标注
    (4, 'fig_26704_q20.png', (348, 66, 528, 165)),   # 第20题几何图
]

d = fitz.open(PDF)
print('页数', d.page_count)
for pno, name, clip in JOBS:
    p = d[pno - 1]
    pix = p.get_pixmap(clip=fitz.Rect(*clip), dpi=200)
    fp = os.path.join(OUT, name)
    pix.save(fp)
    print('  %-22s %dx%d  %.0f KB' % (name, pix.width, pix.height, os.path.getsize(fp) / 1024))
d.close()
