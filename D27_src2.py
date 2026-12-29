# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023年中考数学真题分项汇编(32个专题)(第一期）\专题26 数据的收集整理、描述与分析（第1期）.docx'
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if ('跳绳' in l or '妍妍' in l or '众数' in l) and ('岳阳' in l or '跳绳' in l or '288' in l):
        for j in range(max(0,i-1),min(len(lines),i+8)):
            print(f'[{j}] {lines[j]}')
        print('-'*80)
