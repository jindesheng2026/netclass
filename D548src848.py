# -*- coding: utf-8 -*-
from docx import Document
p=r'E:\jin\netclass\scratch\D652\docx\2017年高考地理真题（新课标Ⅰ）（解析版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '古村落' in t or '江头洲' in t or '明清' in t:
        for j in range(max(0,i-1),min(len(paras),i+10)): print(j,repr(paras[j][:140]))
        print('-----')
