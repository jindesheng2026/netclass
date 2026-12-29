# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学易错题专练\易错点01 实数相关概念及其计算.pdf'
doc=fitz.open(pdf); pg=doc[13]
pix=pg.get_pixmap(dpi=300); pix.save(os.path.join(ROOT,'scratch','D39','zx_p13.png'))
print(pg.get_text())
