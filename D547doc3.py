# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\01 教学资源\初中\八年级\物理\统考真题\未标注城市\八年级下册物理期中复习（易错精选123题41大考点）（解析版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '实心球' in t or '惯性' in t or '沿a方向' in t or '非平衡' in t:
        print('='*50,i,repr(t[:120]))
