# -*- coding: utf-8 -*-
u"""PoC：看符号与文字在 PDF 字符层的真实坐标关系"""
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber
c = sqlite3.connect(r'data\app.db', timeout=60)
p = c.execute('SELECT path FROM resources WHERE id=743366').fetchone()[0]
print(p)
with pdfplumber.open(p) as pdf:
    print(u'页数', len(pdf.pages))
    pg = pdf.pages[8]
    chars = [x for x in pg.chars if x['text'].strip()]
    print(u'字符数', len(chars))
    # 找含「如图」的那一行
    txt = [''.join(x['text'] for x in sorted(chars, key=lambda y: y['x0']))]
    for x in sorted(chars, key=lambda y: (round(y['top']), y['x0']))[:0]:
        pass
    rows = {}
    for x in chars:
        rows.setdefault(round(x['top'] / 6), []).append(x)
    for k in sorted(rows)[:12]:
        s = ''.join(y['text'] for y in sorted(rows[k], key=lambda y: y['x0']))
        print(u'top~%3d  %s' % (k * 6, s[:100]))
