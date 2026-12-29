# -*- coding: utf-8 -*-
import fitz, os
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\青岛（数学）\【青岛】七上数学一课一练-新版\2.2 有理数的乘法与除法（分层练习）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "分类" in t or ("非零" in t and ("/a" in t or "a" in t and "b" in t and "c" in t)):
        print("hit page",i+1)
for i in range(min(doc.page_count,12)):
    pix=doc[i].get_pixmap(dpi=150)
    pix.save(rf"E:\jin\netclass\data\export\_r81_pg{i+1}.png")
doc.close()
print("rendered")
