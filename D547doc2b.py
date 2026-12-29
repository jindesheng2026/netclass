# -*- coding: utf-8 -*-
import os,sys
from docx import Document
p=r'D:\资料库\01 教学资源\初中\八年级\物理\专项训练\人教版\专题04  《声音的特性与利用》压轴培优题型训练（七大题型）（教师版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
for j in range(451,len(paras)): print(j,repr(paras[j][:120]))
