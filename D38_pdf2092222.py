# -*- coding: utf-8 -*-
import fitz, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT)
p=r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\沪科版\11.3 一元一次不等式组（分层练习）.pdf'
print('exists',os.path.exists(p))
doc=fitz.open(p)
for i,page in enumerate(doc):
    t=page.get_text()
    if '整数解' in t and ('3-2x' in t.replace(' ','') or '2x' in t):
        print('='*50,'page',i)
        print(t[:1000])
