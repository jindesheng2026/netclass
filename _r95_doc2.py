# -*- coding: utf-8 -*-
import os, win32com.client as wc
src=r"D:\资料库\01 教学资源\初中\九年级\数学\00 未分类\人教版数学九年级上册《第二十一章+一元一次方程》过关自测卷.doc"
out=r"E:\jin\netclass\data\export\_r95_14707.pdf"
app=wc.Dispatch("KWPS.Application"); app.Visible=False
doc=app.Documents.Open(src, ReadOnly=1)
doc.SaveAs(out, FileFormat=17)
doc.Close(False); app.Quit()
print("已转", out, os.path.exists(out))
