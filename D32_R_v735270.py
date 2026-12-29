# -*- coding: utf-8 -*-
import os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\09 不等式与不等式组\09-不等式的性质-专题训练.docx'
r=textkit.extract_docx(p)
print('type',type(r))
lines=r if isinstance(r,list) else list(r)
for i,line in enumerate(lines):
    if '2x' in str(line) or '2020' in str(line) or 'x与y' in str(line):
        print(i,repr(str(line).strip()))
