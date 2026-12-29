# -*- coding: utf-8 -*-
from docx import Document
def dump(p, rng, tag):
    doc=Document(p); paras=[x.text for x in doc.paragraphs]
    print('#'*20,tag)
    for j in rng:
        if j<len(paras): print(f'--{j}--'); print(paras[j])
dump(r'D:\资料库\01 教学资源\初中\八年级\物理\专项训练\人教版\专题04  《声音的特性与利用》压轴培优题型训练（七大题型）（教师版）.docx',range(453,456),'#2268841')
dump(r'D:\资料库\01 教学资源\初中\八年级\物理\统考真题\未标注城市\八年级下册物理期中复习（易错精选123题41大考点）（解析版）.docx',range(1158,1163),'#2270192')
dump(r'D:\资料库\01 教学资源\初中\八年级\物理\专项训练\人教版\专题01  《长度与时间的测量和运动描述》压轴培优题型训练（九大题型）（教师版）.docx',range(406,411),'#2268616')
