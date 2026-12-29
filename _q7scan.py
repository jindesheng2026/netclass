# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

CASES = [
    (r'E:\jin\netclass\data\tmp_1784843.pdf', u'月亮', 'q1784843'),
    (r'E:\jin\netclass\data\tmp_2152498.pdf', u'水位', 'q2152498'),
]
for path, kw, name in CASES:
    doc = fitz.open(path)
    print('=' * 80, os.path.basename(path), '页数', len(doc))
    pages = [i + 1 for i in range(len(doc)) if kw in doc[i].get_text()]
    print('  关键词 %s -> 页 %s' % (kw, pages))
    for pno in pages[:3]:
        pg = doc[pno - 1]
        pix = pg.get_pixmap(dpi=150)
        f = r'E:\jin\netclass\data\export\%s_p%d_20261214.png' % (name, pno)
        pix.save(f)
        print('  saved', f, pix.width, pix.height)
    doc.close()
