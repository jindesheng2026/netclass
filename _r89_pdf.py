# -*- coding: utf-8 -*-
import fitz, sys, io, os
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf=r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\沪教版（上海试用本）\【沪教54】九上数学期中考试专题复习-新\【专项训练】专题01 相似三角形.pdf"
doc=fitz.open(pdf)
print("pages", doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if ("2a" in t.replace(" ","") or "2𝑎" in t) and ("44" in t) and ("b" in t or "𝑏" in t):
        print("HIT page", i+1)
        print(t[:1500])
# 渲染第29页附近
for pno in (28,29,30):
    if pno<=doc.page_count:
        pg=doc[pno-1]
        pix=pg.get_pixmap(dpi=150)
        out=rf"E:\jin\netclass\data\export\_r89_pdf_p{pno}.png"
        pix.save(out); print("saved", out)
doc.close()
