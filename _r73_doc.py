# -*- coding: utf-8 -*-
import sys, os
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
from docx import Document
src=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\月考\精品解析：广东省深圳市龙华区潜龙学校2020-2021学年八年级下学期第一次月考数学试题2（原卷版）.docx"
print("exists",os.path.exists(src))
doc=Document(src)
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t:
        print(f"[{i}] {t[:150]}")
