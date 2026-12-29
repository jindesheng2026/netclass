# -*- coding: utf-8 -*-
import fitz, os
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\华师大版\【华师】七下数学期末专题复习-25春\七下数学期末复习易错28个考点60题.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "BCD" in t or "生活中的平移" in t or "尺规" in t:
        print("hit",i+1)
for i in range(doc.page_count):
    pix=doc[i].get_pixmap(dpi=150)
    pix.save(rf"E:\jin\netclass\data\export\_r84_pg{i+1}.png")
doc.close()
print("rendered")
