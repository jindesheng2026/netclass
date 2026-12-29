# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
p=r'D:\资料库\01 教学资源\初中\九年级\数学\专项训练\专题1.2 解直角三角形与函数综合（压轴题专项讲练）（北师大版）（学生版）.docx'
print('存在',os.path.exists(p))
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if re.search(r'[kb]\s*=\s*[0-9]',l) and ('k' in l or 'b' in l) and '=' in l:
        if any(x in l for x in ['4k','3k','2k','k+b','b=']):
            print(f'[{i}] {l[:130]}')
