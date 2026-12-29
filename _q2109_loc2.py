# -*- coding: utf-8 -*-
import pymupdf as fitz
P2 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\广东省深圳市福田区2021-2022学年七年级下学期期末数学试题（解析版）.pdf"
doc = fitz.open(P2)
for pno in range(doc.page_count):
    t = doc[pno].get_text()
    if "x " in t and "y" in t and ("÷" in t or "2x" in t):
        hits = []
        for k in ("已知", "2x", "2y", "·2", "÷2"):
            if k in t: hits.append(k)
        if "2x" in t or "2y" in t:
            print("p%d 命中 %r" % (pno + 1, hits))
doc.close()
