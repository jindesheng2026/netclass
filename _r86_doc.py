# -*- coding: utf-8 -*-
import os, sys
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\华师大版-新版\【华师】七下数学一课一练\第7章 一次方程组\《二元一次方程组和它的解》同步检测.doc"
print("exists",os.path.exists(src),os.path.getsize(src))
# 尝试 WPS COM
try:
    import win32com.client
    wps=win32com.client.Dispatch("kwps.Application")
    wps.Visible=False
    doc=wps.Documents.Open(src,ReadOnly=True)
    txt=doc.Content.Text
    doc.Close(False); wps.Quit()
    open(r"E:\jin\netclass\data\export\_r86_doc.txt","w",encoding="utf-8").write(txt)
    print("WPS OK, chars",len(txt))
except Exception as e:
    print("WPS fail:",repr(e))
