# -*- coding: utf-8 -*-
u"""单页逐行对比：cmap 关 vs 开"""
import os, sys, sqlite3, io
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf, pdfplumber

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 739760
PNO = int(sys.argv[2]) if len(sys.argv) > 2 else 1
PAGEI = PNO - 1
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
path = c.execute('SELECT path FROM resources WHERE id=?', (RID,)).fetchone()['path']

doc = pymupdf.open(path)
import textkit
cmaps = textkit._font_cmaps(doc)


def rows(patch):
    with pdfplumber.open(path) as pdf:
        p = pdf.pages[PAGEI]
        if patch:
            n = textkit.cmap_patch_page(p, doc[PAGEI])
            print(u'  补字 %d' % n)
        out = [(r['text'], r['x0'], r['top'], r['bottom'], len(r['chars'])) for r in p.extract_text_lines(x_tolerance=2, y_tolerance=4)]
    return out


for patch in (False, True):
    print('=' * 70)
    print(u'cmap=%s 第%d页' % (patch, PNO))
    for t, x0, tp, bt, nc in rows(patch)[:12]:
        print(u'   top=%-7.2f x0=%-6.1f chars=%-3d %r' % (tp, x0, nc, t[:70]))
doc.close()
