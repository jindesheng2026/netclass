# -*- coding: utf-8 -*-
import re
import pymupdf as fitz
P2 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\广东省深圳市福田区2021-2022学年七年级下学期期末数学试题（解析版）.pdf"
doc = fitz.open(P2)
for pno in range(doc.page_count):
    s = re.sub(r"\s+", "", doc[pno].get_text())
    for pat in (r"11\.", r"12\.", r"13\."):
        m = re.search(pat, s)
        if m:
            print("p%d [%s] %s" % (pno + 1, pat, s[m.start(): m.start() + 120]))
            break
doc.close()
