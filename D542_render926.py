# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学押题预测卷（一）\数学（连云港卷）.pdf'
doc=fitz.open(p)
for idx,tag in ((2,'stu2'),(16,'sol17')):
    pg=doc[idx]
    pix=pg.get_pixmap(dpi=220)
    out=os.path.join('scratch','D542',f'926_{tag}.png')
    pix.save(out); print(out, pix.width, pix.height)
