# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学一课一练-新版\1.4.1 有理数的加法（分层练习）.pdf'
doc=fitz.open(pdf)
pg=doc[16]
for b in pg.get_text('blocks'):
    if '求' in b[4] and ('绝对值' in b[4] or 'a' in b[4]):
        print('y=%.0f'%b[1], repr(b[4][:120]))
        pix=pg.get_pixmap(clip=fitz.Rect(0,b[1]-6,pg.rect.width,b[1]+120),dpi=300)
        pix.save(os.path.join(ROOT,'scratch','D39','p16_q25.png'))
        print('saved')
