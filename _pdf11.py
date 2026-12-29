# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db
p=r'D:\资料库\01 教学资源\初中\九年级\数学\统考真题\期末\广东省深圳市红岭中学初中部2022-2023学年九年级上学期数学期末卷（原卷版）.pdf'
print('exists', os.path.exists(p))
try:
    import fitz
    d=fitz.open(p)
    print('pages',d.page_count)
    for i in range(min(d.page_count,6)):
        t=d[i].get_text()
        if 'x−y' in t or 'x-y' in t or 'x y' in t:
            print('== page',i+1,'==')
            print(t[:1800])
            break
except Exception as e:
    print('fitz err',e)
