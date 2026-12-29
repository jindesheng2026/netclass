# -*- coding: utf-8 -*-
import fitz, os
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\翼教版-新版\【冀教】八下数学单元检测-新版\第20章 一次函数（基础卷）.pdf"
doc=fitz.open(p)
out=r'E:\jin\netclass\scratch\D542'
os.makedirs(out,exist_ok=True)
for i in (15,16):
    pg=doc[i]
    pix=pg.get_pixmap(dpi=200)
    fp=os.path.join(out,f'page{i}.png'); pix.save(fp); print(fp,pix.width,pix.height)
