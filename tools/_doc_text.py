# -*- coding: utf-8 -*-
"""用 Word COM 把 .doc/.docx 抽成纯文本（只读，不改原文件）"""
import os, sys
os.chdir(r"E:\jin\netclass")
import win32com.client as win32

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else r"data\export\_doc_text.txt"
app = win32.Dispatch('Word.Application')
app.Visible = False
app.DisplayAlerts = 0
doc = app.Documents.Open(os.path.abspath(src), ReadOnly=True, ConfirmConversions=False)
try:
    txt = doc.Content.Text
finally:
    doc.Close(0)
    app.Quit()
with open(out, "w", encoding="utf-8") as f:
    f.write(txt)
print("字数", len(txt), "->", out)
