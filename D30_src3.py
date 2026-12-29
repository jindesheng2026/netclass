# -*- coding: utf-8 -*-
import os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import textkit
p=r'D:\资料库\01 教学资源\初中\九年级\数学\模拟卷\广东省深圳市罗湖翠园初级学校2021-2022学年九年级上学期10月月考适应性练习数学试题（解析版）.docx'
lines,imgs=textkit.extract_docx(p)
print('行数',len(lines),'图',len(imgs))
for i,l in enumerate(lines):
    if '红球' in l or '黄球' in l or '0.25' in l or '频率' in l:
        for j in range(max(0,i-2),min(len(lines),i+8)):
            print(f'[{j}] {lines[j][:130]}')
        print('='*80)
