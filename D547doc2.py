# -*- coding: utf-8 -*-
import os,sys
from docx import Document
p=r'D:\资料库\01 教学资源\初中\八年级\物理\专项训练\人教版\专题04  《声音的特性与利用》压轴培优题型训练（七大题型）（教师版）.docx'
doc=Document(p)
paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '六点半' in t or '火车' in t or '音叉' in t or '示波器' in t:
        print('='*50,i,repr(t[:110]))
