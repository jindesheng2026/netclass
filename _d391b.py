# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\18 平行四边形\18-三角形的中位线-九大题型.docx'
d=Document(p)
for i in range(112,126):
    t=d.paragraphs[i].text
    print('--%d--'%i,repr(t[:200]))
print('==== 详解 ====')
for i in range(749,760):
    t=d.paragraphs[i].text
    print('--%d--'%i,repr(t[:200]))
