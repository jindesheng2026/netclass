# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\高中\高一\数学\统考真题\期中\2022-2023学年深圳市龙津中学高一(上)期中数学试卷.pdf'
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '偶函数' in t and ('故选' in t or '解' in t) and i>2:
        idx=t.find('偶函数')
        print('=== page',i,'===')
        print(t[max(0,idx-200):idx+500])
# 也扫所有含“故选”且 8. 附近
print('----- 答案页扫描 -----')
for i,page in enumerate(doc):
    t=page.get_text()
    if '8．' in t or '8.' in t:
        if '故选' in t:
            print('page',i, t[t.find('8'):t.find('8')+300])
doc.close()
