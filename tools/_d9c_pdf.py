# -*- coding: utf-8 -*-
"""卷5909 原 .doc -> PDF + 纯文本（只读）"""
import os, sys
os.chdir(r"E:\jin\netclass")
import win32com.client as win32

SRC = r"D:\资料库\01 教学资源\初中\七年级\数学\00 未分类\2.1整式练习题(含答案).doc"
PDF = r"E:\jin\netclass\data\export\d9c_5909.pdf"
TXT = r"E:\jin\netclass\data\export\d9c_5909.txt"

app = win32.Dispatch('Word.Application')
app.Visible = False
app.DisplayAlerts = 0
doc = app.Documents.Open(os.path.abspath(SRC), ReadOnly=True, ConfirmConversions=False)
try:
    txt = doc.Content.Text
    open(TXT, 'w', encoding='utf-8').write(txt)
    print('字数', len(txt))
    doc.SaveAs2(PDF, FileFormat=17)
    print('pdf', PDF, os.path.getsize(PDF))
finally:
    doc.Close(0)
    app.Quit()
