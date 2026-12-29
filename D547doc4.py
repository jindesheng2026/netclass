# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\03 招生运营\第15讲 暑假预习成果测试卷（第1~4章）（教师版）-新七年级数学暑假讲义（北师大版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '麦粒' in t or '棋盘' in t or '生长' in t or '倍' in t and ('树' in t or '年' in t):
        print('='*50,i,repr(t[:120]))
