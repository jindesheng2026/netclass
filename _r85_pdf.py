# -*- coding: utf-8 -*-
import fitz, os
jobs=[(742798,r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2024-2025学年深圳实验学校7上期末数学试卷答案.pdf"),
      (742003,r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\2019-2020年深圳市福田区红岭中学七上期中数学试卷.pdf")]
for rid,src in jobs:
    doc=fitz.open(src)
    print("RID",rid,"pages",doc.page_count)
    kw="多项式" if rid==742798 else "傍晚"
    for i in range(doc.page_count):
        t=doc[i].get_text()
        if kw in t:
            print(" hit",i+1)
            pix=doc[i].get_pixmap(dpi=150)
            pix.save(rf"E:\jin\netclass\data\export\_r85_{rid}_pg{i+1}.png")
    doc.close()
print("done")
