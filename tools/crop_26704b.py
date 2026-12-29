# -*- coding: utf-8 -*-
r"""crop_26704b.py —— 拆选项图（交通标识 4 张 + 数轴 4 张）+ 第20题图"""
import os, sys
sys.stderr = open(os.devnull, 'w')
import fitz

PDF = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\3.龙岗区2020-2021学年第二学期期中联考八年级数学试题+答案_removed.pdf'
OUT = r'E:\jin\netclass\data\media\26704'
os.makedirs(OUT, exist_ok=True)
M = 9.0  # margin pt

JOBS = [
    (1, 'fig_26704_q2a.png', (72.2, 312.2, 124.8, 364.8)),
    (1, 'fig_26704_q2b.png', (180.7, 312.2, 233.3, 364.8)),
    (1, 'fig_26704_q2c.png', (276.0, 312.2, 328.6, 364.8)),
    (1, 'fig_26704_q2d.png', (380.6, 312.2, 433.2, 364.8)),
    (1, 'fig_26704_q5a.png', (72.2, 581.2, 153.2, 610.4)),
    (1, 'fig_26704_q5b.png', (276.0, 582.0, 363.0, 610.6)),
    (1, 'fig_26704_q5c.png', (71.6, 627.2, 142.9, 658.0)),
    (1, 'fig_26704_q5d.png', (276.6, 631.8, 362.9, 658.1)),
    (4, 'fig_26704_q20.png', (348, 66, 528, 165)),
]

d = fitz.open(PDF)
for pno, name, b in JOBS:
    clip = fitz.Rect(b[0] - M, b[1] - M, b[2] + M, b[3] + M)
    pix = d[pno - 1].get_pixmap(clip=clip, dpi=220)
    fp = os.path.join(OUT, name)
    pix.save(fp)
    print('  %-22s %dx%d  %.0f KB' % (name, pix.width, pix.height, os.path.getsize(fp) / 1024))
d.close()
print('完成')
