# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, r"E:\jin\netclass")
from docx import Document
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必背知识手册（公式、定理、结论图表)(10份）\05 图形及其变换（公式、定理、结论图表）.docx"
d = Document(p)
paras = [x.text.strip() for x in d.paragraphs if x.text.strip()]
for i in range(28, 45):
    print("[%d] %s" % (i, paras[i][:260]))
