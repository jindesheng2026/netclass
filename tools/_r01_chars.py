# -*- coding: utf-8 -*-
"""R01 诊断：打印指定卷/页的字符级坐标，看上下标/分数在 PDF 里到底是什么"""
import sqlite3, sys, os
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
rid = int(sys.argv[1])
pg = int(sys.argv[2]) if len(sys.argv) > 2 else 0
key = sys.argv[3] if len(sys.argv) > 3 else None
r = c.execute("SELECT path,name,ext FROM resources WHERE id=?", (rid,)).fetchone()
print(r['name'], r['ext'], r['path'])

import pdfplumber
with pdfplumber.open(r['path']) as pdf:
    print('页数', len(pdf.pages))
    if pg >= len(pdf.pages):
        pg = 0
    page = pdf.pages[pg]
    chars = [ch for ch in page.chars if ch['text'].strip()]
    print('页%d 字符 %d' % (pg, len(chars)))
    # 找关键字符所在行（含分数/指数疑点），按 y 分条打印
    rows = {}
    for ch in chars:
        k = round(ch['top'], 1)
        rows.setdefault(k, []).append(ch)
    for k in sorted(rows)[:40]:
        cs = sorted(rows[k], key=lambda x: x['x0'])
        t = ''.join(x['text'] for x in cs)
        sz = sorted({round(x['size'], 1) for x in cs})
        tp = sorted({round(x['top'], 1) for x in cs})
        print('y=%7.1f sz=%s n=%2d | %s' % (k, sz, len(cs), t[:70]))
