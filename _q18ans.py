# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import pymupdf as fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\人教版\第4章 整式的加减（综合测试）_2.pdf'
doc=fitz.open(p)
for pno in range(len(doc)):
    t=doc[pno].get_text()
    if u'2y' in t and (u'原式' in t or u'先化简' in t):
        i=t.find(u'原式')
        if i<0: i=t.find(u'先化简')
        print('--- p%d ---'%(pno+1))
        print(t[max(0,i-150):i+600].replace(chr(10),'~'))
doc.close()
