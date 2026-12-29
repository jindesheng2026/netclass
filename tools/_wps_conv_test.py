# -*- coding: utf-8 -*-
"""WPS 环境下把 .doc 转 docx：试几种 SaveAs 写法，找能用的。"""
import os, sys
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import sqlite3
c = sqlite3.connect(r"data/app.db")
src = c.execute("select path from resources where id=9163").fetchone()[0]
print("src", src, os.path.exists(src))
dst_dir = r"E:\jin\netclass\data\_doc_cache"
os.makedirs(dst_dir, exist_ok=True)

import pythoncom
import win32com.client
pythoncom.CoInitialize()
app = None
for prog in ("KWPS.Application", "Word.Application", "WPS.Application"):
    try:
        app = win32com.client.DispatchEx(prog)
        print("connected", prog)
        break
    except Exception as e:
        print("fail", prog, str(e)[:60])
if app is None:
    sys.exit("no word app")
try:
    app.Visible = False
except Exception:
    pass
try:
    app.DisplayAlerts = 0
except Exception:
    pass

doc = None
try:
    doc = app.Documents.Open(src, ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False)
    print("opened")
    variants = [
        ("SaveAs2 16", lambda p: doc.SaveAs2(p, 16)),
        ("SaveAs 16", lambda p: doc.SaveAs(p, 16)),
        ("SaveAs2 12(docx?)", lambda p: doc.SaveAs2(p, 12)),
        ("ExportAsFixedFormat? skip", None),
    ]
    for name, fn in variants:
        if fn is None:
            continue
        p = os.path.join(dst_dir, "test_%s.docx" % name.split()[0].replace("(", "_"))
        try:
            if os.path.exists(p):
                os.remove(p)
            fn(p)
            ok = os.path.exists(p) and os.path.getsize(p) > 0
            print("  %-18s -> %s %s" % (name, "OK" if ok else "no file",
                                        (os.path.getsize(p) // 1024 if os.path.exists(p) else 0), ))
            if ok:
                break
        except Exception as e:
            print("  %-18s ERR %s" % (name, str(e)[:80]))
finally:
    try:
        if doc is not None:
            doc.Close(False)
    except Exception:
        pass
    try:
        app.Quit()
    except Exception:
        pass
