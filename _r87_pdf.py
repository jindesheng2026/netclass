# -*- coding: utf-8 -*-
import fitz, os
src=r"D:\资料库\01 教学资源\初中\七年级\数学\专项训练\青岛版\专题9.1 二元一次方程组的解法【十大题型】（举一反三）（解析版）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "2022" in t and ("溆浦" in t or "怀化" in t or "整体" in t or "换元" in t):
        print("hit",i+1)
        pix=doc[i].get_pixmap(dpi=150); pix.save(rf"E:\jin\netclass\data\export\_r87_pdf_pg{i+1}.png")
doc.close()
print("done")
