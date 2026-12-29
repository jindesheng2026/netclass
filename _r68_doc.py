# -*- coding: utf-8 -*-
import os, sys, win32com.client as win32, pythoncom
src=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\华师大版-新版\【华师】七下数学一课一练\第8章 一元一次不等式\《解一元一次不等式》综合练习.doc"
pythoncom.CoInitialize()
word=win32.Dispatch("Word.Application"); word.Visible=False
doc=word.Documents.Open(src, ReadOnly=True)
paras=[]
for p in doc.Paragraphs:
    t=p.Range.Text.strip()
    if t: paras.append(t)
print("段落数:",len(paras))
for i,t in enumerate(paras):
    if i>=60: print(i,repr(t[:120]))
doc.Close(False); word.Quit(); pythoncom.CoUninitialize()
