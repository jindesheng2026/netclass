# -*- coding: utf-8 -*-
import fitz, os
pdf=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\浙教版\第14讲 二元一次方程组90道计算题专项训练（9大题型）（解析版）.pdf'
doc=fitz.open(pdf)
print('页数',doc.page_count)
out=r'E:\jin\netclass\data\export\_r105_tmp739533'; os.makedirs(out,exist_ok=True)
for i in range(min(3,doc.page_count)):
    pg=doc[i]; pix=pg.get_pixmap(matrix=fitz.Matrix(2,2))
    fp=os.path.join(out,f'p{i+1}.png'); pix.save(fp); print(fp,pix.width,pix.height)
doc.close()
