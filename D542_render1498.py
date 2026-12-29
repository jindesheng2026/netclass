# -*- coding: utf-8 -*-
import fitz, os
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\2020-2021学年广东省深圳市宝安区八年级（下）期中数学试卷.pdf"
doc=fitz.open(p); out=r'E:\jin\netclass\scratch\D542'; os.makedirs(out,exist_ok=True)
for i in (0,6):
    pg=doc[i]; pix=pg.get_pixmap(dpi=220)
    fp=os.path.join(out,f'1498_p{i}.png'); pix.save(fp); print(fp)
