# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学押题预测卷（一）\数学（连云港卷）.pdf'
doc=fitz.open(p); pg=doc[17]
clip=fitz.Rect(53.8,99.1,162.6,183.1)
pix=pg.get_pixmap(dpi=300,clip=clip)
out=os.path.join('scratch','D542','926_fig.png')
pix.save(out); print(out,pix.width,pix.height)
