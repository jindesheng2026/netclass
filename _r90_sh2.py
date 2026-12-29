# -*- coding: utf-8 -*-
import fitz, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学押题预测卷（一）\数学（上海卷01）.pdf"
doc=fitz.open(pdf)
for pno in (3,14):
    pix=doc[pno-1].get_pixmap(dpi=150); out=rf"E:\jin\netclass\data\export\_r90_sh_p{pno}.png"; pix.save(out); print("saved",out)
doc.close()
