# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
src=r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题09 一元一次不等式（组）中含参数问题的七类综合题型（压轴题专项训练）（学生版）.docx"
doc=Document(src)
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t:
        print(f"[{i}] {t[:130]}")
