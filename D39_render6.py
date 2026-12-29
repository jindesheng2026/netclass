# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学一课一练-新版\1.4.1 有理数的加法（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[16]
pix=pg.get_pixmap(clip=fitz.Rect(0,315,pg.rect.width,395),dpi=300)
pix.save(os.path.join(ROOT,'scratch','D39','p16_q25combo3.png'))
print('done')
