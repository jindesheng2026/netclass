# -*- coding: utf-8 -*-
import os, sys, win32com.client as win32, pythoncom
def dump(src):
    pythoncom.CoInitialize()
    word=win32.Dispatch("Word.Application"); word.Visible=False
    doc=word.Documents.Open(src, ReadOnly=True)
    paras=[p.Range.Text.strip() for p in doc.Paragraphs if p.Range.Text.strip()]
    doc.Close(False); word.Quit(); pythoncom.CoUninitialize()
    return paras
for tag,src in [("741246",r"D:\资料库\01 教学资源\初中\七年级\数学\同步练\华师大版\《解一元一次不等式》综合练习.doc"),
                ("740417",r"D:\资料库\01 教学资源\初中\七年级\数学\同步练\1.4　有理数的乘法与除法　课时练.doc")]:
    print("#"*20,tag)
    if not os.path.exists(src): print("缺源",src); continue
    ps=dump(src)
    for i,t in enumerate(ps):
        if "判断" in t or "√" in t or "×" in t or "答案" in t or "参考" in t:
            print(i,repr(t[:140]))
