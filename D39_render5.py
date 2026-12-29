# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.2 等式的基本性质（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[13]
pix=pg.get_pixmap(clip=fitz.Rect(0,330,pg.rect.width,430),dpi=300)
pix.save(os.path.join(ROOT,'scratch','D39','p13_q3sol.png'))
print('done')
