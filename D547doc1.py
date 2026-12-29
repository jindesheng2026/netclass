# -*- coding: utf-8 -*-
import os,sys
from docx import Document
p=r'D:\资料库\04 待归类\新增初中数学试卷\七上数学\北师（数学）\新七上数学期末复习专题（北师大）\专题02 有理数及其运算（易错必刷40题12种题型专项训练）（解析版）.docx'
doc=Document(p)
paras=[x.text for x in doc.paragraphs]
print('段落数',len(paras))
for i,t in enumerate(paras):
    if '32' in t and ('×' in t or '×' in t):
        print('='*50,i)
        for j in range(max(0,i-1),min(len(paras),i+12)):
            print(j,repr(paras[j][:100]))
