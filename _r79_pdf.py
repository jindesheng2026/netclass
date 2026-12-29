# -*- coding: utf-8 -*-
import fitz, os
os.chdir(r"E:\jin\netclass")
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2023-2024学年深圳市龙岗区百合外国语学校8上期中数学试卷+答案.pdf"
doc=fitz.open(p); print("pages",doc.page_count)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if "2x+1" in t or ("代数式" in t and "填空" in t):
        pix=pg.get_pixmap(dpi=150); pix.save(rf"data\export\_r79_pg{i+1}.png")
        print("hit page",i+1)
