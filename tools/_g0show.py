# -*- coding: utf-8 -*-
import sys, os, re
APP = r"E:\jin\netclass"
sys.path.insert(0, APP)
import reparse_pdf_img as pdfimg
import parser, sqlite3

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
for rid in (17648, 17786):
    path = con.execute("select path from resources where id=?", (str(rid),)).fetchone()[0]
    tmp = os.path.join(APP, "data", "export", "_g0chk", str(rid))
    os.makedirs(tmp, exist_ok=True)
    lines, nimg = pdfimg.lines_with_images(path, tmp, 'g%db' % rid)
    qs = parser.try_multi_set(lines, subject='数学', unit_hint='')
    if qs is None:
        qs = parser.parse_lines(lines, unit_hint='', subject='数学')
    for q in qs:
        st = q.get('stem') or ''
        if '【IMG:' in st:
            print("=" * 70)
            print("卷", rid, "题", q.get('seq'))
            print(repr(st[:600]))
            print()
    break
con.close()
