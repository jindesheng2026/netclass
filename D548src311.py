# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\01 教学资源\初中\九年级\数学\专项训练\通用\2023年陕西省中考数学试卷(教师版).docx'
import os
print('存在',os.path.exists(p))
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '环道' in t or '外环路' in t or '交通枢纽' in t:
        for j in range(max(0,i-2),min(len(paras),i+14)): print(j,repr(paras[j][:150]))
        print('-----')
