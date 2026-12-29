# -*- coding: utf-8 -*-
import docx, sys, re
p1=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\苏科版\【苏科】九上数学专题复习\第四章 等可能条件下的概率（单元重点综合测试）.docx'
d=docx.Document(p1)
print('=== #1777822 原卷段落（含38人附近）===')
for i,p in enumerate(d.paragraphs):
    t=p.text.strip()
    if '38' in t or ('众数' in t and '中位' in t):
        for j in range(max(0,i-3), min(len(d.paragraphs), i+4)):
            print('[%d] %r' % (j, d.paragraphs[j].text))
        print('-'*60)
print('=== 表格 ===')
for ti,tb in enumerate(d.tables):
    for ri,row in enumerate(tb.rows[:4]):
        print(ti, ri, [c.text.strip() for c in row.cells])
