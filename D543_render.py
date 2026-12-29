# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\北师大版\【北师】八上数学一课一练-新版\2.2 平方根与立方根（分层练习）.pdf'
doc=fitz.open(p)
for idx,tag in ((0,'stu0'),(11,'sol11'),(10,'sol10')):
    pix=doc[idx].get_pixmap(dpi=220)
    out=os.path.join('scratch','D543',f'723_{tag}.png')
    os.makedirs('scratch/D543',exist_ok=True)
    pix.save(out); print(out,pix.width,pix.height)
