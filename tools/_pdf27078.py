# -*- coding: utf-8 -*-
import pymupdf
p = r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\2023-2024学年深圳市坪山区8下期末数学试卷及答案.pdf"
doc = pymupdf.open(p)
print("页数", doc.page_count)
for i in range(doc.page_count):
    t = doc[i].get_text()
    if "分式方程" in t or "地砖镶嵌" in t:
        print("=== page", i + 1)
        for ln in t.split(chr(10)):
            if ln.strip():
                print("   ", repr(ln[:100]))
