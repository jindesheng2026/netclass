# -*- coding: utf-8 -*-
import fitz,re
p=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\沪教版（五四制）\第13章 分式（20类题型突破）.pdf'
doc=fitz.open(p)
KW=['最简公分母','无意义','增根','x+5','x -3','x-3','m 的取值','m< 4','m＜4']
for i,page in enumerate(doc):
    t=page.get_text()
    if any(k in t for k in KW):
        # 找该页所有 题干->故选 片段
        for m in re.finditer(r'[^。\n]*(?:最简公分母|无意义|增根|分式)[^。\n]*。?[^。\n]*故选[：:]\s*[A-D]',t):
            print(f'p{i}', m.group(0)[:120])
doc.close()
