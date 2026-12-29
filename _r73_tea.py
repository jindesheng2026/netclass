# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
src=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\月考\精品解析：广东省深圳市龙华区潜龙学校2020-2021学年八年级下学期第一次月考数学试题2（解析版）.docx"
doc=Document(src)
ps=[p.text.strip() for p in doc.paragraphs]
for i,t in enumerate(ps):
    if "智力测验" in t or ("18" in t and "答对" in t):
        for j in range(i,min(i+7,len(ps))):
            if ps[j]: print(f"[{j}] {ps[j][:200]}")
        print("-"*30)
