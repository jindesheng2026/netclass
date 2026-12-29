# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\湘教（数学）\【湘教】七上数学一课一练-新版\1.2.3 绝对值（分层练习）.pdf'
doc=fitz.open(pdf); pg=doc[10]
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        t=''.join(s['text'] for s in l['spans'])
        if '7' in t and ('x' in t or 'x' in t):
            print(round(l['bbox'][1],1),repr(t),[round(x,1) for x in l['bbox']])
pix=pg.get_pixmap(dpi=300)
pix.save(os.path.join(ROOT,'scratch','D39','p10_q24.png'))
print('saved')
