# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, r"E:\jin\netclass")
from docx import Document
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必背知识手册（公式、定理、结论图表)(10份）\05 图形及其变换（公式、定理、结论图表）.docx"
d = Document(p)
paras = [x.text.strip() for x in d.paragraphs if x.text.strip()]
print("段落数:", len(paras))
for i, t in enumerate(paras):
    if ("资阳" in t) or ("将军饮马" in t) or ("703" in t) or re.match(r"^70\d", t):
        print("\n[%d] %s" % (i, t[:400]))
print("\n=== 表格数:", len(d.tables))
for ti, tb in enumerate(d.tables):
    for ri, row in enumerate(tb.rows):
        s = " | ".join(c.text.strip().replace("\n", " ") for c in row.cells)
        if "资阳" in s or "703" in s:
            print("表%d 行%d: %s" % (ti, ri, s[:400]))
