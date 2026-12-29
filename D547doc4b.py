# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\03 招生运营\第15讲 暑假预习成果测试卷（第1~4章）（教师版）-新七年级数学暑假讲义（北师大版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
for j in range(236,256): print(j,repr(paras[j][:140]))
