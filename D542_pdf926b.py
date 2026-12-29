# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学押题预测卷（一）\数学（连云港卷）.pdf'
doc=fitz.open(p)
for idx in (16,17):
    pg=doc[idx]
    print('=== 页',idx,'尺寸',pg.rect)
    for im in pg.get_images(full=True):
        xref=im[0]
        try:
            rects=pg.get_image_rects(xref)
            for r in rects: print('  xref',xref,'rect',[round(v,1) for v in r])
        except Exception as e: print('  err',e)
