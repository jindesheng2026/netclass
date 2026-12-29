# -*- coding: utf-8 -*-
import fitz, os
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\沪教54（数学）\【沪教54】七上数学一课一练-新版\12.2.4 分组分解法（分层练习）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "x³+y³" in t or "x3+y3" in t or "8x" in t and "因式分解" in t or "提公因式法" in t:
        print("hit",i+1, [k for k in ["x³+y³","8x","提公因式"] if k in t])
for i in range(doc.page_count):
    pix=doc[i].get_pixmap(dpi=150)
    pix.save(rf"E:\jin\netclass\data\export\_r83_pg{i+1}.png")
doc.close()
print("rendered")
