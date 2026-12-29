# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\08 二元一次方程组\08-三元一次方程组的解法-专题训练.docx'
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if ('8x' in l or '8x﹣y' in l or '5x' in l or '三元' in l) and ('z' in l):
        for j in range(max(0,i-1),min(len(lines),i+4)):
            print(f'[{j}] {lines[j]}')
        print('-'*80)
