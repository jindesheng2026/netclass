# -*- coding: utf-8 -*-
import fitz, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习讲练测（二）\微专题18 中考中填空题的热考题型.pdf"
doc=fitz.open(pdf); print("pages",doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if ("−27" in t or "-27" in t) and ("烟台" in t):
        print("HIT", i+1)
        print(t)
for pno in (32,33,34):
    if pno<=doc.page_count:
        pix=doc[pno-1].get_pixmap(dpi=150); out=rf"E:\jin\netclass\data\export\_r90_pdf2_p{pno}.png"; pix.save(out); print("saved",out)
doc.close()
