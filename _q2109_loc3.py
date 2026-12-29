# -*- coding: utf-8 -*-
import re
import pymupdf as fitz
P2 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\广东省深圳市福田区2021-2022学年七年级下学期期末数学试题（解析版）.pdf"
doc = fitz.open(P2)
for pno in range(doc.page_count):
    t = doc[pno].get_text()
    s = re.sub(r"\s+", "", t)
    if "x−y=2" in s or "x-y=2" in s:
        print("p%d 命中" % (pno + 1))
        i = s.find("x−y=2")
        if i < 0: i = s.find("x-y=2")
        print("  ", s[max(0, i - 60): i + 90])
doc.close()
