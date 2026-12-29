# -*- coding: utf-8 -*-
import fitz, os
src=r"D:\资料库\01 教学资源\初中\七年级\数学\专项训练\沪科版\第2章 整式及其加减（5个易错点）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "升幂" in t or "排列" in t:
        print("hit",i+1)
    pix=doc[i].get_pixmap(dpi=150)
    pix.save(rf"E:\jin\netclass\data\export\_r82_pg{i+1}.png")
doc.close()
print("rendered")
