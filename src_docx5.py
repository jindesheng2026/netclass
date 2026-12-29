# -*- coding: utf-8 -*-
from docx import Document
def scan(path,kws,label):
    doc=Document(path)
    paras=[p.text for p in doc.paragraphs]
    print('####',label,'paras',len(paras))
    for i,t in enumerate(paras):
        if any(k in t for k in kws):
            for j in range(i,min(i+10,len(paras))):
                if paras[j].strip(): print(paras[j])
            print()
scan(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\14 整式的乘除与因式分解\14-幂的运算-重难点题型.docx',
     ['3a+2b','π','零指数','任何非零'], '735348 幂的运算')
scan(r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题】（不分版本）\14 整式的乘除与因式分解\14-整式乘法与因式分解中的求值问题-专题训练（30道）.docx',
     ['9，（a','a+b）²＝9','a²+b²','45'], '735349 求值')
