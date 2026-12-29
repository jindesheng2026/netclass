# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
files=[
("25037", r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题07 等腰三角形中多解问题的五类综合题型（压轴题专项训练）（教师版）.docx",321),
("25045", r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题09 一元一次不等式（组）中含参数问题的七类综合题型（压轴题专项训练）（教师版）.docx",70),
]
for rid,src,anchor in files:
    print("#"*20,rid)
    doc=Document(src)
    ps=[p.text.strip() for p in doc.paragraphs]
    for i in range(anchor,min(anchor+8,len(ps))):
        if ps[i]: print(f"[{i}] {ps[i][:220]}")
