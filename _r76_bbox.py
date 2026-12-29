# -*- coding: utf-8 -*-
import fitz
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳中学八上期末数学试卷（含答案解析）.pdf"
doc=fitz.open(p)
pg=doc[1]
print("page rect",pg.rect)
for img in pg.get_images(full=True):
    xref=img[0]
    for b in pg.get_image_rects(xref):
        print("xref",xref,"bbox",[round(v,1) for v in b])
print("--- text blocks around 11 ---")
for b in pg.get_text("blocks"):
    t=b[4].strip().replace("\n"," ")
    if any(k in t for k in ["11.","解集","kx","x＜","x<","选项","A．","B．","C．","D．","第10","10."]):
        print([round(v,1) for v in b[:4]],t[:40])
