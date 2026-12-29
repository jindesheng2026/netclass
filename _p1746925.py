# -*- coding: utf-8 -*-
import sys
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（1-4）】\专项02-同类项与合并同类项-重难点题型.docx'
d=Document(p)
for i,para in enumerate(d.paragraphs):
    t=para.text
    if '5' in t and ('化简之后为单项式' in t or '怀安' in t):
        print('--- para',i,'---')
        print(t)
        for r in para.runs:
            print(repr(r.text), 'sup' if r.font.superscript else '', 'sub' if r.font.subscript else '')
