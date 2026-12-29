# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'D:\资料库\01 教学资源\初中\九年级\数学\专项训练\专题2.5 销售利润问题——二次函数的应用（压轴题专项讲练）（北师大版）（教师版）.docx'
lines,imgs=textkit.extract_docx(p)
for i,l in enumerate(lines):
    if re.search(r'[0-9.]*k\+b\s*=|k\+b\s*=',l):
        print(f'[{i}] {l[:150]}')
