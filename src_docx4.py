# -*- coding: utf-8 -*-
from docx import Document
def scan(path,kws,label):
    doc=Document(path)
    paras=[p.text for p in doc.paragraphs]
    print('####',label,'paras',len(paras))
    for i,t in enumerate(paras):
        if any(k in t for k in kws):
            print(f'--- i{i} ---')
            for j in range(i,min(i+12,len(paras))):
                if paras[j].strip(): print(paras[j])
            print()
scan(r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\初中数学【专项练习题（1-4 ）】（数学）\02-同类项与合并同类项-重难点题型.docx',
     ['3x﹣2x','7x³﹣3x³','同类项与合并同类项'], '731305 同类项')
scan(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\11 三角形\11-与三角形有关的线段-八大题型.docx',
     ['分割成两个等腰三角形','分割成两个直角三角形'], '735293 三角形分割')
