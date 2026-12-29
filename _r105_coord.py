# -*- coding: utf-8 -*-
import fitz
pdf=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\浙教版\第14讲 二元一次方程组90道计算题专项训练（9大题型）（解析版）.pdf'
doc=fitz.open(pdf)
pg=doc[0]
words=pg.get_text("words")  # x0,y0,x1,y1,word,block,line,wordno
# 只看顶部题干区 y0<300
for w in sorted([w for w in words if w[1]<300], key=lambda z:(round(z[1],1),z[0])):
    print(f"y={w[1]:6.1f} x={w[0]:6.1f}  {w[4]!r}")
doc.close()
