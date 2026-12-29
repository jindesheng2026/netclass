# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

CASES = [
    (r'E:\jin\netclass\data\tmp_2122268.pdf', [u'分割成7个图形', u'分割成 7 个图形'], 'q2122268'),
    (r'E:\jin\netclass\data\tmp_2103216.pdf', [u'负整数指数幂'], 'q2103216'),
]
for path, kws, name in CASES:
    doc = fitz.open(path)
    print('=' * 90, os.path.basename(path), '页数', len(doc))
    for kw in kws:
        pages = [i + 1 for i in range(len(doc)) if kw in doc[i].get_text()]
        print('  %s -> %s' % (kw, pages))
    doc.close()
