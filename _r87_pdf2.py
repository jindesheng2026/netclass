# -*- coding: utf-8 -*-
import win32com.client, os
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\华师大版-新版\【华师】七下数学单元检测卷\2020-2021学年华东师大版数学七年级下册 第6章　一元一次方程 章节复习.doc"
out=r"E:\jin\netclass\data\export\_r87_doc.pdf"
wps=win32com.client.Dispatch("kwps.Application"); wps.Visible=False
doc=wps.Documents.Open(src,ReadOnly=True)
doc.SaveAs(out,17)  # 17 = wdFormatPDF
doc.Close(False); wps.Quit()
print("pdf ok",os.path.exists(out))
