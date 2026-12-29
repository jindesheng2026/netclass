# -*- coding: utf-8 -*-
import fitz, os
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳中学八上期末数学试卷（含答案解析）.pdf"
doc=fitz.open(p); pg=doc[1]
os.chdir(r"E:\jin\netclass")
for xref in (70,):
    d=doc.extract_image(xref)
    out=rf"data\export\_r76_x{xref}.{d['ext']}"
    open(out,"wb").write(d["image"])
    print(xref,d["ext"],d["width"],d["height"],len(d["image"]))
