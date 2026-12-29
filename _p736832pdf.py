# -*- coding: utf-8 -*-
import os, sys
src=r'E:\BaiduNetdiskDownload\初中整理266\九年级\九年级上册(1)\九上数学\9上 数学 各版本\苏科版\【苏科】九上数学专题复习\第四章 等可能条件下的概率（单元重点综合测试）.docx'
pdf=r'E:\jin\netclass\data\tmp_1777822.pdf'
if not os.path.exists(pdf):
    import win32com.client as w
    app=w.Dispatch('Word.Application'); app.Visible=False
    doc=app.Documents.Open(src, ReadOnly=True)
    doc.SaveAs2(pdf, FileFormat=17)
    doc.Close(False); app.Quit()
print('pdf exists:', os.path.exists(pdf))
import pymupdf
d=pymupdf.open(pdf)
print('pages', d.page_count)
for i in range(d.page_count):
    t=d[i].get_text()
    if '38' in t and '众数' in t:
        print('HIT page', i+1)
        pix=d[i].get_pixmap(dpi=170)
        out=r'E:\jin\netclass\data\export\1777822_原卷p%d.png'%(i+1)
        pix.save(out); print('saved',out, os.path.getsize(out))
