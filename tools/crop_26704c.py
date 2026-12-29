# -*- coding: utf-8 -*-
r"""crop_26704c.py —— 第 5 题数轴整图（含 ABCD 标注）"""
import os, sys
sys.stderr = open(os.devnull, 'w')
import fitz

PDF = r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\3.龙岗区2020-2021学年第二学期期中联考八年级数学试题+答案_removed.pdf'
OUT = r'E:\jin\netclass\data\media\26704'
d = fitz.open(PDF)
pix = d[0].get_pixmap(clip=fitz.Rect(45, 570, 380, 668), dpi=240)
fp = os.path.join(OUT, 'fig_26704_q5all.png')
pix.save(fp)
print('fig_26704_q5all.png %dx%d %.0f KB' % (pix.width, pix.height, os.path.getsize(fp) / 1024))
d.close()
