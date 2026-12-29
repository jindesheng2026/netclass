# -*- coding: utf-8 -*-
import fitz
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳中学八上期末数学试卷（含答案解析）.pdf"
doc=fitz.open(p); pg=doc[9]
for img in pg.get_images(full=True):
    x=img[0]
    for b in pg.get_image_rects(x):
        print("xref",x,"bbox",[round(v,1) for v in b])
print("--- blocks ---")
for b in pg.get_text("blocks"):
    print([round(v,1) for v in b[:4]],b[4].strip().replace("\n"," ")[:36])
