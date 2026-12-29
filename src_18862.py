# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\初中\九年级\物理\中考真题\2017年广东省深圳市中考物理试卷（含答案解析）.pdf'
doc=fitz.open(p)
full=[]
for i,page in enumerate(doc):
    t=page.get_text()
    full.append((i,t))
kw='卫星电话'
for i,t in full:
    if kw in t:
        idx=t.find(kw)
        print('=== page',i,'===')
        print(t[max(0,idx-400):idx+500])
doc.close()
