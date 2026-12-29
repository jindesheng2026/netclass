# -*- coding: utf-8 -*-
import fitz, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\沪教版\【沪教54】七下数学期末专题复习-25春\七下期末真题百题大通关（基础版）.pdf'
doc=fitz.open(p)
print('页数',len(doc))
for i,page in enumerate(doc):
    t=page.get_text()
    if '非负整数' in t or ('2x' in t and '5' in t and '≤0' in t.replace(' ','')):
        print('='*60,'page',i)
        print(t[:1200])
