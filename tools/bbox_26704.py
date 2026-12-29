# -*- coding: utf-8 -*-
r"""bbox_26704.py —— 打印第 1 页和第 4 页的图像 bbox"""
import os, sys
sys.stderr = open(os.devnull, 'w')
import fitz

PDF = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\3.龙岗区2020-2021学年第二学期期中联考八年级数学试题+答案_removed.pdf'
d = fitz.open(PDF)
for pno in (1, 4):
    p = d[pno - 1]
    print('=== 第 %d 页 尺寸 %.1f x %.1f ===' % (pno, p.rect.width, p.rect.height))
    infos = p.get_image_info()
    for i, inf in enumerate(infos):
        b = inf['bbox']
        print('  图%d bbox=(%.1f, %.1f, %.1f, %.1f) %dx%d' % (i, b[0], b[1], b[2], b[3],
              inf.get('width', 0), inf.get('height', 0)))
    dr = p.get_drawings()
    print('  绘图块数:', len(dr))
    if dr:
        xs0 = min(x['rect'].x0 for x in dr); ys0 = min(x['rect'].y0 for x in dr)
        xs1 = max(x['rect'].x1 for x in dr); ys1 = max(x['rect'].y1 for x in dr)
        print('  绘图总包络: (%.1f, %.1f, %.1f, %.1f)' % (xs0, ys0, xs1, ys1))
d.close()
