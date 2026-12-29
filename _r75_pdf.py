# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import fitz
src=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市南山第二外国语学校（集团）2022-2023学年八年级上学期期中考试数学试卷（原卷版）.pdf"
print("exists",os.path.exists(src))
doc=fitz.open(src)
for pi,page in enumerate(doc):
    t=page.get_text()
    if "云梯" in t or "消防车" in t:
        print("="*20,"page",pi)
        print(t)
doc.close()
