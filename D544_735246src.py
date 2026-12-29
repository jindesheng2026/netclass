# -*- coding: utf-8 -*-
import os,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
from docx import Document
src=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\08 二元一次方程组\08-三元一次方程组的解法-专题训练.docx'
doc=Document(src)
out=[]
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t: out.append(f'[P{i}] {t}')
for ti,tb in enumerate(doc.tables):
    out.append(f'=== TABLE {ti} rows={len(tb.rows)} ===')
    for ri,row in enumerate(tb.rows):
        cells=[c.text.strip().replace("\n"," / ") for c in row.cells]
        out.append(f'R{ri}: '+' | '.join(cells))
dst=r'E:\jin\netclass\scratch\D544\735246_src.txt'
open(dst,'w',encoding='utf-8').write('\n'.join(out))
print('段落',len(doc.paragraphs),'表格',len(doc.tables),'写入',dst,'字节',os.path.getsize(dst))
