# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\北师大版\【北师】九上数学专题复习\第2章 一元二次方程（3类知识拓展）.docx'
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if '一元二次方程' in l and ('2−m' in l or 'm²' in l or 'm^' in l or '≠0' in l or '最高次数' in l):
        for j in range(max(0,i-2),min(len(lines),i+6)):
            print(f'[{j}] {lines[j][:150]}')
        print('='*80)
