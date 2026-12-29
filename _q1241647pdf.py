# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf
p=r'D:\资料库\01 教学资源\初中\九年级\数学\00 未分类\2022年广东省深圳市南山区南山实验集团九年级下学期数学线上调研试卷（解析版）.pdf'
doc=pymupdf.open(p)
print('页数',doc.page_count)
for i in range(min(6,doc.page_count)):
    t=doc[i].get_text()
    if '下列计算正确' in t:
        print('=== 第 %d 页 ==='%(i+1))
        j=t.find('下列计算正确')
        print(t[max(0,j-60):j+700])
        break
else:
    print('前6页没找到，扫全篇')
    for i in range(doc.page_count):
        t=doc[i].get_text()
        if '下列计算正确' in t:
            print('=== 第 %d 页 ==='%(i+1))
            j=t.find('下列计算正确')
            print(t[max(0,j-60):j+700])
            break
