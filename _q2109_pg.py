# -*- coding: utf-8 -*-
import os
import pymupdf as fitz
OUT = r"E:\jin\netclass\data\export"
P1 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2022-2023学年深圳市南山区7下期末数学试卷及答案.pdf"
P2 = r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\广东省深圳市福田区2021-2022学年七年级下学期期末数学试题（解析版）.pdf"
for p, tag, pages in ((P1, "q2109740", [6, 20, 21]), (P2, "q2145111", [1, 9])):
    doc = fitz.open(p)
    for pno in pages:
        pix = doc[pno - 1].get_pixmap(dpi=170)
        fn = os.path.join(OUT, "%s_p%d_20261214.png" % (tag, pno))
        pix.save(fn)
        print("%s → %s (%dx%d)" % (pno, fn, pix.width, pix.height))
    doc.close()
