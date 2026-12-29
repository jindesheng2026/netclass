# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\翼教版\【翼教】七下数学一课一练-25春\6.1 二元一次方程组（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[5]
pix=pg.get_pixmap(dpi=300); pix.save(os.path.join(ROOT,'scratch','D39','yx_p5.png'))
print(pg.get_text())
