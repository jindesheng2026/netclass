# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\人教版\【人教】九下数学一课一练\26.2 实际问题与反比例函数 同步练习.docx'
doc=Document(p)
paras=[x.text.strip() for x in doc.paragraphs]
def show(a,b,tag):
    print('='*30,tag)
    for i in range(a,b):
        if i<len(paras) and paras[i]: print(i,'|',paras[i][:200])
show(85,100,'学生版 85-100')
show(520,575,'解析版 520-575')
