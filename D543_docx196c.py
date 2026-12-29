# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
from docx import Document
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\人教版\【人教】九下数学一课一练\26.2 实际问题与反比例函数 同步练习.docx'
doc=Document(p)
print('表格数',len(doc.tables))
for ti,t in enumerate(doc.tables):
    rows=[]
    for r in t.rows:
        rows.append([c.text.strip() for c in r.cells])
    flat=' '.join(' '.join(r) for r in rows)
    if any(k in flat for k in ('动力臂','动力','L','F','2.0','120','151','300','杠杆','0.5','1.0','1.5')):
        print('=== 表',ti,'===')
        for r in rows: print('  ',r)
