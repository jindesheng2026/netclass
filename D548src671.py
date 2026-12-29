# -*- coding: utf-8 -*-
from docx import Document
p=r'E:\jin\netclass\scratch\D652\docx\2018年广东省深圳市中考物理真题（解析卷）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '感应' in t or '门把手' in t or '光敏开关' in t:
        for j in range(max(0,i-1),min(len(paras),i+9)): print(j,repr(paras[j][:140]))
        print('-----')
