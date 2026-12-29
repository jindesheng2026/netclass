# -*- coding: utf-8 -*-
from docx import Document
p=r'D:\资料库\01 教学资源\初中\八年级\物理\专项训练\人教版\专题01  《长度与时间的测量和运动描述》压轴培优题型训练（九大题型）（教师版）.docx'
doc=Document(p); paras=[x.text for x in doc.paragraphs]
print('段落',len(paras))
for i,t in enumerate(paras):
    if '丙车' in t or '三辆汽车' in t or '树木向西' in t or '参照物' in t:
        print('='*50,i,repr(t[:120]))
