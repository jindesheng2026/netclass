# -*- coding: utf-8 -*-
import os,sys
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\初中数学【专项练习题（1-4 ）】（数学）\01-绝对值-专题培优.docx'
d=Document(p)
paras=[x.text for x in d.paragraphs]
for i,t in enumerate(paras):
    if '2021' in t or ('a﹣b' in t) or ('a-b' in t and 'c' in t and '2020' in t):
        for j in range(max(0,i-1),min(len(paras),i+14)):
            print(j, repr(paras[j]))
        print('='*80)
