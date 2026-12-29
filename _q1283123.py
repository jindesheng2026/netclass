# -*- coding: utf-8 -*-
import pymupdf
path=r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2022-2023学年深圳市南山实验教育集团8上期中数学试卷+答案.pdf'
d=pymupdf.open(path)
for i,pg in enumerate(d):
    t=pg.get_text()
    if u'立方根' in t:
        print('### page',i+1,'len',len(t))
        print(t[:1200])
        print('...')
d.close()
