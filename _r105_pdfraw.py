# -*- coding: utf-8 -*-
import fitz, os
PDF=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\浙教版\第14讲 二元一次方程组90道计算题专项训练（9大题型）（解析版）.pdf'
print('exists', os.path.exists(PDF))
doc=fitz.open(PDF)
print('pages', doc.page_count)
for pno in [1,2]:
    if pno>=doc.page_count: continue
    t=doc[pno].get_text()
    print(f'===== p{pno+1} 原文 repr 前 600 字 =====')
    print(repr(t[:600]))
doc.close()
