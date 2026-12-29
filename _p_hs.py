# -*- coding: utf-8 -*-
from docx import Document
for p in [r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（1-4）】\专项02-多项式-重难点题型.docx']:
    d=Document(p)
    for i,para in enumerate(d.paragraphs):
        if '汉寿县期中' in para.text and '多项式' in para.text:
            print('--- para',i,'---'); print(para.text)
            for r in para.runs:
                print(repr(r.text),'sup' if r.font.superscript else '')
            break
