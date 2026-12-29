# -*- coding: utf-8 -*-
import fitz
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳中学八上期末数学试卷（含答案解析）.pdf"
doc=fitz.open(p)
for i,pg in enumerate(doc):
    t=pg.get_text()
    if "2x" in t and "kx+b" in t and ("解集" in t or "数形结合" in t):
        print("page",i+1, [l for l in t.split("\n") if "kx+b" in l or "解集" in l][:3])
