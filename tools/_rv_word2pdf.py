# -*- coding: utf-8 -*-
"""测 Word→PDF 转换是否可行、多快：拿 R02 的 44505（docx）和 R07 的 30774（doc）各转一次。"""
import os, sys, time
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\media\review\src'
os.makedirs(OUT, exist_ok=True)

import win32com.client
t0 = time.time()
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
try:
    word.AutomationSecurity = 3  # 禁宏
except Exception:
    pass
word.DisplayAlerts = 0

for rid in (44505, 30774):
    r = db.q1('SELECT id,name,path,ext FROM resources WHERE id=?', (rid,))
    dst = os.path.join(OUT, '%d.pdf' % rid)
    if os.path.exists(dst):
        print(rid, '已存在', os.path.getsize(dst)); continue
    t = time.time()
    try:
        doc = word.Documents.Open(r['path'], ReadOnly=True, AddToRecentFiles=False, Visible=False)
        doc.SaveAs(dst, FileFormat=17)
        doc.Close(0)
        print(rid, 'OK', '%d B' % os.path.getsize(dst), '%.1fs' % (time.time() - t))
    except Exception as e:
        print(rid, 'FAIL', e)
try:
    word.Quit()
except Exception:
    pass
print('总耗时 %.1fs' % (time.time() - t0))

import pymupdf
for rid in (44505, 30774):
    p = os.path.join(OUT, '%d.pdf' % rid)
    if not os.path.exists(p):
        continue
    d = pymupdf.open(p)
    print(rid, 'pages', d.page_count)
    q = db.q1('SELECT stem FROM questions WHERE resource_id=? AND pickable=1 ORDER BY id LIMIT 1', (rid,))
    import re
    key = re.sub(r'【IMG:[^】]*】', '', q['stem'] or '')
    key = re.sub(r'\s', '', key)[:20]
    print('  key', key)
    hit = None
    for i in range(d.page_count):
        txt = re.sub(r'\s', '', d[i].get_text())
        if key and key in txt:
            hit = i + 1
            break
    print('  命中页', hit)
    d.close()
