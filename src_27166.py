# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\广东省深圳外国语学校2022-2023学年八年级上学期期末数学试卷（原卷版）.pdf'
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '图象不经过' in t or '不经过' in t or ('一次函数' in t and '象限' in t):
        idx=t.find('不经过')
        if idx<0: idx=t.find('一次函数')
        print('--- p',i,'---')
        print(t[max(0,idx-150):idx+250])
doc.close()
