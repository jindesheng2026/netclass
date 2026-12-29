# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'D:\资料库\01 教学资源\初中\九年级\数学\专项训练\专题1.2 解直角三角形与函数综合（压轴题专项讲练）（北师大版）（教师版）.docx'
print('存在',os.path.exists(p))
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if re.search(r'[0-9]k\+b\s*=|k\+b\s*=',l) and '=' in l:
        print(f'[{i}] {l[:140]}')
