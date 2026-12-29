# -*- coding: utf-8 -*-
import sys, glob, os
from docx import Document
DIR=r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练"
targets={
 "专题07 等腰三角形":"专题07 等腰三角形中多解问题的五类综合题型（压轴题专项训练）（教师版）.docx",
 "专题09 一元一次不等式":"专题09 一元一次不等式（组）中含参数问题的七类综合题型（压轴题专项训练）（教师版）.docx",
}
for key,fn in targets.items():
    p=os.path.join(DIR,fn)
    print("#"*100)
    print(key, "存在:", os.path.exists(p))
    if not os.path.exists(p): continue
    doc=Document(p)
    for idx,par in enumerate(doc.paragraphs):
        t=par.text.strip()
        if t:
            print(f"[{idx}] {t[:90]}")
