# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\北京（数学）\【北京】七上数学一课一练-新版\1.10 有理数的混合运算（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[11]
# 第3题区域: 找 "互为倒数" 行 y
blocks=pg.get_text('dict')
for b in blocks['blocks']:
    for l in b.get('lines',[]):
        t=''.join(s['text'] for s in l['spans'])
        if '倒数' in t:
            y0=l['bbox'][1]; print('倒数行 y=',round(y0,1),repr(t))
pix=pg.get_pixmap(dpi=300,clip=fitz.Rect(0,blocks['blocks'][0]['bbox'][1],pg.rect.width,pg.rect.height))
pix.save(os.path.join(ROOT,'scratch','D39','bj110_p11.png'))
print('saved')
