# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\高中\高一\数学\统考真题\期中\2022-2023学年深圳市龙津中学高一(上)期中数学试卷.pdf'
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if 'xf' in t or ('偶函数' in t and 'f (2)' in t) or 'xf (x)' in t:
        for kw in ['xf','偶函数','f (2)','f（2）']:
            if kw in t:
                idx=t.find(kw)
                print('=== page',i,'kw',kw,'===')
                print(t[max(0,idx-300):idx+400])
                break
doc.close()
