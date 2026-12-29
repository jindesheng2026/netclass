# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\01 教学资源\【北师大版】2025初中数学举一反三\2024九年级数学下册举一反三（北师大）\专题3.10 求与圆有关的阴影部分的面积的技巧五大题型\专题3.10 求与圆有关的阴影部分的面积的技巧五大题型（教师版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
for i,t in enumerate(paras):
    if '海曙外国语' in t or '阴影部分的面积' in t and '正三角形' in t:
        for j in range(i,min(i+8,len(paras))): print(j,repr(paras[j][:120]))
        print('---')
