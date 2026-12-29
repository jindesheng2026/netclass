# -*- coding: utf-8 -*-
"""Word(.doc/.docx) → PDF，独立进程跑，供 review_kit 调。

用法：python w2pdf.py <源文件> <目标.pdf>
退出码：0 成功，1 参数问题，2 转换失败。
"""
import sys
import os
import traceback

src, dst = sys.argv[1], sys.argv[2]

try:
    import pythoncom
    import win32com.client
except Exception as e:
    print('no pywin32: %s' % e)
    sys.exit(2)

pythoncom.CoInitialize()
word = None
try:
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        word.AutomationSecurity = 3  # 禁宏
    except Exception:
        pass
    doc = word.Documents.Open(src, ReadOnly=True, AddToRecentFiles=False,
                              ConfirmConversions=False, PasswordDocument='')
    doc.SaveAs(dst, FileFormat=17)  # 17 = wdFormatPDF
    doc.Close(0)
    ok = os.path.exists(dst) and os.path.getsize(dst) > 20000
    print('OK %d' % (os.path.getsize(dst) if os.path.exists(dst) else 0))
    code = 0 if ok else 2
except Exception:
    traceback.print_exc()
    code = 2
finally:
    if word is not None:
        try:
            word.Quit()
        except Exception:
            pass
    try:
        pythoncom.CoUninitialize()
    except Exception:
        pass
sys.exit(code)
