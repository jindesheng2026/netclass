# -*- coding: utf-8 -*-
import fitz
pdf=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\浙教版\第14讲 二元一次方程组90道计算题专项训练（9大题型）（解析版）.pdf'
doc=fitz.open(pdf)
t=doc[0].get_text()
print(t[:1200])
doc.close()
