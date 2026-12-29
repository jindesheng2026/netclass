# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\高中\高一\数学\统考真题\期中\2022-2023学年深圳市龙津中学高一(上)期中数学试卷.pdf'
doc=fitz.open(p)
print('pages',len(doc))
for i,page in enumerate(doc):
    t=page.get_text()
    head=t.strip()[:30].replace('\n',' ')
    has_ans='答案' in t or '故选' in t or '【答案】' in t
    print(i, len(t), 'ans='+str(has_ans), head)
doc.close()
