# -*- coding: utf-8 -*-
from docx import Document
p=r'E:\jin\netclass\scratch\D652\docx\2016年高考地理真题（新课标Ⅰ）（解析版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '虾池' in t or '渗水' in t or '隔水层' in t:
        for j in range(max(0,i-1),min(len(paras),i+10)): print(j,repr(paras[j][:130]))
        print('-----')
