# -*- coding: utf-8 -*-
import fitz, os
p=r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\沪教版\【沪教54】七下数学期末专题复习-25春\七下期末真题百题大通关（基础版）.pdf'
doc=fitz.open(p); page=doc[1]
clip=fitz.Rect(40,455,800,482)
pix=page.get_pixmap(dpi=300,clip=clip)
out=r'E:\jin\netclass\scratch\D38\p1868851_q17.png'
pix.save(out); print('saved',out,pix.width,pix.height)
