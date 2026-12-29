# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
files={
"25037": r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题07 等腰三角形中多解问题的五类综合题型（压轴题专项训练）（教师版）.docx",
"25045": r"D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题09 一元一次不等式（组）中含参数问题的七类综合题型（压轴题专项训练）（教师版）.docx",
}
for rid,src in files.items():
    print("#"*20,rid,os.path.exists(src))
    if not os.path.exists(src): continue
    doc=Document(src)
    for i,p in enumerate(doc.paragraphs):
        t=p.text.strip()
        if any(k in t for k in ("盐城","变式2-2","如图是关于","变式4-4","分割成一个直角三角形")):
            print(f"[{i}] {t[:200]}")
