# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\人教版\第4章 整式的加减（综合测试）_2.pdf'
doc=fitz.open(p)
for pno in range(9, 19):
    t=doc[pno].get_text()
    print('=== p%d (%d字) ==='%(pno+1,len(t)))
    print(t[:500].replace(chr(10),'~'))
    print()
doc.close()
