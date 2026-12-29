# -*- coding: utf-8 -*-
import os,sys,fitz
ROOT=r'E:\jin\netclass'; os.chdir(ROOT)
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\2026秋-新版-9上数学 各版本\冀教版-新版\【冀教】九上数学知识梳理-新版\第23章 数据分析与统计估计（易错题）.pdf'
doc=fitz.open(p); os.makedirs('scratch/D543',exist_ok=True)
for idx,tag in ((12,'018_stu12'),(45,'018_sol45')):
    pix=doc[idx].get_pixmap(dpi=220)
    out=os.path.join('scratch/D543',f'{tag}.png'); pix.save(out); print(out,pix.width,pix.height)
