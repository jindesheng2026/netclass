# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2026中考数学二轮题型专练\【题型专练】05 相似三角形的基本八大模型.pdf'
lines,imgs=textkit.extract_pdf(p)
for i,l in enumerate(lines):
    if 'DEC' in l or ('CE' in l and '1.5' in l) or '相似三角形' in l and '1.5' in l:
        for j in range(max(0,i-4),min(len(lines),i+6)):
            print(f'[{j}] {lines[j][:130]}')
        print('='*80)
