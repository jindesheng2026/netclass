# -*- coding: utf-8 -*-
import fitz, os
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\翼教版-新版\【冀教】八下数学单元检测-新版\第20章 一次函数（基础卷）.pdf"
doc=fitz.open(p)
out=r'E:\jin\netclass\scratch\D542'
pg=doc[3]; pix=pg.get_pixmap(dpi=200)
fp=os.path.join(out,'page3.png'); pix.save(fp); print(fp)
