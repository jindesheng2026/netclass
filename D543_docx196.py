# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\人教版\【人教】九下数学一课一练\26.2 实际问题与反比例函数 同步练习.docx'
from docx import Document
doc=Document(p)
for i,para in enumerate(doc.paragraphs):
    t=para.text.strip()
    if t and any(k in t for k in ('120','151','300','302','反比例','1/12','m·n','N','牛','压力','压强')):
        print(i,'|',t[:160])
