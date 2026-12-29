# -*- coding: utf-8 -*-
import fitz, os
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳中学八上期末数学试卷（含答案解析）.pdf"
doc=fitz.open(p)
print("pages",doc.page_count)
os.chdir(r"E:\jin\netclass")
for i in range(min(doc.page_count,12)):
    pg=doc[i]
    pix=pg.get_pixmap(dpi=140)
    pix.save(rf"data\export\_r76_pg{i+1}.png")
print("rendered")
