# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\冀教（数学）\【冀教】七上数学一课一练-新版\3.4 代数式的值（分层练习）.pdf'
doc=fitz.open(pdf)
for i,pg in enumerate(doc):
    t=pg.get_text().replace('\n',' ')
    if ('5' in t and '2' in t and ('x' in t and 'y' in t) and ('x+y' in t.replace(' ','') or '≥' in t or '0' in t)):
        print('page',i,':',t[:260])
pix=doc[22].get_pixmap(dpi=300)
pix.save(os.path.join(ROOT,'scratch','D39','jj_p22.png'))
print('saved p22')
