# -*- coding: utf-8 -*-
import os, sys, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
pdf=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.2 等式的基本性质（分层练习）.pdf'
doc=fitz.open(pdf)
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
for pno in [1,13]:
    pg=doc[pno]
    for b in pg.get_text('blocks'):
        x0,y0,x1,y1=b[0],b[1],b[2],b[3]; txt=b[4]
        if '补全' in txt or ('等式性质1' in txt and '乘以' in txt):
            print('--- page',pno,'y=%.0f'%y0,'---'); print(txt[:300])
            pix=pg.get_pixmap(clip=fitz.Rect(x0-4,y0-4,x1+4,y1+4),dpi=300)
            out=os.path.join(ROOT,'scratch','D39','p%d_%d.png'%(pno,int(y0)))
            pix.save(out); print('saved',out)
