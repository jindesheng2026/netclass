# -*- coding: utf-8 -*-
import fitz
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\沪教版（五四制）\第13章 分式（20类题型突破）.pdf'
doc=fitz.open(p)
KW=['无意义','增根','最简公分母']
for i,page in enumerate(doc):
    t=page.get_text()
    for k in KW:
        if k in t:
            idx=0
            while True:
                idx=t.find(k,idx)
                if idx<0: break
                print(f'p{i}[{k}]', t[max(0,idx-60):idx+90].replace('\n',' '))
                idx+=1
            break
doc.close()
