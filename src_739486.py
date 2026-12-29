# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\沪教版（五四制）\第13章 分式（20类题型突破）.pdf'
doc=fitz.open(p)
print('pages',len(doc))
for i,page in enumerate(doc):
    t=page.get_text()
    n=t.count('故选')
    if n>0 or '答案' in t:
        print('p',i,'len',len(t),'故选',n)
doc.close()
