# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf
p=r'D:\资料库\01 教学资源\初中\九年级\数学\00 未分类\【第一章：数与式】第03讲 分式（练习）.pdf'
doc=pymupdf.open(p)
print('页数',doc.page_count)
for i in range(doc.page_count):
    t=doc[i].get_text()
    if '绥化市' in t and '计算' in t:
        for j in [k for k in range(len(t)) if t.startswith('绥化市',k)]:
            print('=== p%d ==='%(i+1))
            print(t[max(0,j-120):j+300].replace('\n','⏎'))
            print()
doc.close()
