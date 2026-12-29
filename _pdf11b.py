# -*- coding: utf-8 -*-
import sys
import pymupdf
p=r'D:\资料库\01 教学资源\初中\九年级\数学\统考真题\期末\广东省深圳市红岭中学初中部2022-2023学年九年级上学期数学期末卷（原卷版）.pdf'
d=pymupdf.open(p)
for i in range(d.page_count):
    t=d[i].get_text()
    print('==== page',i+1,'len',len(t))
    print(t[:700].replace('\n','|'))
