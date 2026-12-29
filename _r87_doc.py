# -*- coding: utf-8 -*-
import os
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\华师大版-新版\【华师】七下数学单元检测卷\2020-2021学年华东师大版数学七年级下册 第6章　一元一次方程 章节复习.doc"
try:
    import win32com.client
    wps=win32com.client.Dispatch("kwps.Application"); wps.Visible=False
    doc=wps.Documents.Open(src,ReadOnly=True)
    txt=doc.Content.Text
    doc.Close(False); wps.Quit()
    open(r"E:\jin\netclass\data\export\_r87_doc.txt","w",encoding="utf-8").write(txt)
    print("WPS OK chars",len(txt))
except Exception as e:
    print("fail",repr(e))
