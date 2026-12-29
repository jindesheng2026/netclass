# -*- coding: utf-8 -*-
"""单独试 .doc：换几卷，看是不是全部打不开，还是个别文件问题。"""
import os, sys, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import db
OUT = r'E:\jin\netclass\data\media\review\src'
os.makedirs(OUT, exist_ok=True)

rows = db.qall("SELECT id,name,path FROM resources WHERE lower(ext)='doc' AND path IS NOT NULL AND length(path)>0 LIMIT 6")
for r in rows:
    print(r['id'], os.path.exists(r['path']), r['path'][-60:])

import win32com.client, pythoncom
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    word.AutomationSecurity = 3
except Exception:
    pass
for r in rows[:4]:
    dst = os.path.join(OUT, '%d.pdf' % r['id'])
    t = time.time()
    try:
        doc = word.Documents.Open(r['path'], ReadOnly=True, AddToRecentFiles=False,
                                  ConfirmConversions=False, PasswordDocument='')
        doc.SaveAs(dst, FileFormat=17)
        print(r['id'], 'OK', os.path.getsize(dst), '%.1fs' % (time.time() - t))
        doc.Close(0)
    except Exception as e:
        print(r['id'], 'FAIL', repr(e)[:120])
        try:
            word.Documents.Close(0)
        except Exception:
            pass
try:
    word.Quit()
except Exception:
    pass
