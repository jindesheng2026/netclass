# -*- coding: utf-8 -*-
import fitz, os
src=r"D:\资料库\01 教学资源\初中\七年级\数学\专项训练\湘教版\第3章 一元一次不等式（组）（9类题型突破）.pdf"
doc=fitz.open(src)
print("pages",doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if "分式不等式" in t or ("x-2" in t and "x+1" in t):
        print("hit",i+1)
        pix=doc[i].get_pixmap(dpi=150); pix.save(rf"E:\jin\netclass\data\export\_r88_pdf_pg{i+1}.png")
doc.close(); print("done")
