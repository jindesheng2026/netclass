# -*- coding: utf-8 -*-
import fitz, sys, io, os
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\湘教版\【湘教】九上数学期中考试专题复习-新\【专项训练】专题03 图形的相似.pdf"
doc=fitz.open(pdf)
print("pages", doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if "OA" in t and ("AD" in t) and ("位似" in t) and ("1:2" in t or "1：2" in t):
        print("HIT page", i+1)
        print(t)
# 渲染 19 页附近
for pno in (18,19,20):
    if pno<=doc.page_count:
        pix=doc[pno-1].get_pixmap(dpi=150)
        out=rf"E:\jin\netclass\data\export\_r90_pdf_p{pno}.png"; pix.save(out); print("saved",out)
doc.close()
