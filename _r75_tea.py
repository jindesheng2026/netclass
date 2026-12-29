# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
src=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市南山第二外国语学校（集团）2022-2023学年八年级上学期期中考试数学试卷（解析版）.docx"
doc=Document(src)
ps=[p.text.strip() for p in doc.paragraphs]
for i,t in enumerate(ps):
    if "云梯" in t or ("消防车" in t):
        for j in range(i,min(i+14,len(ps))):
            if ps[j]: print(f"[{j}] {ps[j][:200]}")
        print("-"*30)
