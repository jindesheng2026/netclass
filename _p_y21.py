# -*- coding: utf-8 -*-
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\初中数学【专项练习题（1-4 ）】（数学）\01-数轴贯穿有理数的八种考法-重难点题型.docx'
d=Document(p)
for para in d.paragraphs:
    if '2019' in para.text and '﹣1' in para.text:
        print(para.text[:160])
        seg=[(repr(r.text),'sup' if r.font.superscript else '') for r in para.runs]
        print(seg)
        break
