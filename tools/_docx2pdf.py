# -*- coding: utf-8 -*-
"""把改好的 docx 转成 PDF，用于检查排版（Word/WPS COM）"""
import os

DOC = r'E:\jin\netclass\金老师网校-使用说明.docx'
PDF = r'E:\jin\netclass\data\export\_preview_使用说明.pdf'

try:
    import win32com.client as w
except ImportError:
    print('no pywin32')
    raise SystemExit(1)

app = None
for pid in ('Word.Application', 'KWPS.Application', 'WPS.Application'):
    try:
        app = w.gencache.EnsureDispatch(pid) if pid == 'Word.Application' else w.Dispatch(pid)
        print('用', pid)
        break
    except Exception as e:
        print(pid, '失败', e)

if app is None:
    raise SystemExit('没有可用的 Word/WPS COM')

app.Visible = False
try:
    app.DisplayAlerts = 0
except Exception:
    pass
d = app.Documents.Open(DOC, ReadOnly=True)
d.ExportAsFixedFormat(PDF, 17) if hasattr(d, 'ExportAsFixedFormat') else d.SaveAs(PDF, 17)
d.Close(0)
app.Quit()
print('PDF', PDF, os.path.getsize(PDF) // 1024, 'KB')
