# -*- coding: utf-8 -*-
import docx
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\上海54版\【上海54】九下数学专题复习\第二十八章 统计初步（12类题型突破）.docx'
d=docx.Document(p)
found=0
for i,pa in enumerate(d.paragraphs):
    t=pa.text.strip()
    if '捐款' in t and ('30' in t or '平均数' in t):
        found+=1
        for j in range(max(0,i-1), min(len(d.paragraphs), i+2)):
            print('[%d] %r' % (j, d.paragraphs[j].text))
        print('-'*70)
        if found>4: break
print('表格:')
for ti,tb in enumerate(d.tables):
    hdr=[c.text.strip() for c in tb.rows[0].cells]
    if any('捐款' in h for h in hdr):
        for row in tb.rows[:3]:
            print(ti,[c.text.strip() for c in row.cells])
